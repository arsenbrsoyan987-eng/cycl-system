"""Загрузка статического сайта в Selectel Object Storage (S3-совместимый API).

Креды берутся из окружения (не храните их в файлах проекта):

    export SELECTEL_S3_ACCESS_KEY=...
    export SELECTEL_S3_SECRET_KEY=...

Запуск:

    python3 tools/deploy_selectel.py --bucket cycl-system --dry-run
    python3 tools/deploy_selectel.py --bucket cycl-system
    python3 tools/deploy_selectel.py --bucket cycl-system --website

Скрипт:
  * загружает index.html, privacy.html, offer.html, css/, js/, assets/;
  * ставит Content-Type по расширению и Cache-Control (html — no-cache, ассеты — долго);
  * с --website настраивает статический сайт (index.html как IndexDocument);
  * с --public делает объекты публично читаемыми через bucket policy.

Никаких зависимостей: только стандартная библиотека.
"""

import argparse
import datetime
import hashlib
import hmac
import mimetypes
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent

DEFAULT_ENDPOINT = "https://s3.storage.selcloud.ru"
DEFAULT_REGION = "ru-1"

SKIP_DIRS = {".git", ".shots", "tools", "photos", "__pycache__"}
SKIP_FILES = {".DS_Store", "README.md"}

CACHE = {
    ".html": "no-cache",
    ".css": "public, max-age=3600",
    ".js": "public, max-age=3600",
    ".svg": "public, max-age=604800",
    ".jpg": "public, max-age=604800",
    ".jpeg": "public, max-age=604800",
    ".png": "public, max-age=604800",
    ".webp": "public, max-age=604800",
    ".ico": "public, max-age=604800",
}


def sign(key: bytes, msg: str) -> bytes:
    return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()


def signing_key(secret: str, date: str, region: str, service: str) -> bytes:
    k = sign(("AWS4" + secret).encode("utf-8"), date)
    k = sign(k, region)
    k = sign(k, service)
    return sign(k, "aws4_request")


def uri_encode(value: str, safe: str = "/") -> str:
    return quote(value, safe=safe)


def canonical_query(params: dict) -> str:
    if not params:
        return ""
    items = sorted((uri_encode(k, ""), uri_encode(v, "")) for k, v in params.items())
    return "&".join(f"{k}={v}" for k, v in items)


canonical_query_string = canonical_query


def build_request(method, endpoint, bucket, key, body, access, secret, region,
                  headers=None, query=None, now=None):
    """Собирает подписанный запрос SigV4. Возвращает (url, headers, body)."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    amz_date = now.strftime("%Y%m%dT%H%M%SZ")
    date_stamp = now.strftime("%Y%m%d")

    host = endpoint.replace("https://", "").replace("http://", "").rstrip("/")
    canonical_uri = "/" + uri_encode(bucket, "")
    if key:
        canonical_uri += "/" + uri_encode(key, "/")

    payload_hash = hashlib.sha256(body or b"").hexdigest()

    hdrs = {
        "host": host,
        "x-amz-content-sha256": payload_hash,
        "x-amz-date": amz_date,
    }
    if headers:
        hdrs.update({k.lower(): v for k, v in headers.items()})

    signed_headers = ";".join(sorted(hdrs))
    canonical_headers = "".join(f"{k}:{hdrs[k].strip()}\n" for k in sorted(hdrs))
    canonical_query = canonical_query_string(query or {})

    canonical_request = "\n".join(
        [method, canonical_uri, canonical_query, canonical_headers, signed_headers, payload_hash]
    )

    scope = f"{date_stamp}/{region}/s3/aws4_request"
    string_to_sign = "\n".join(
        [
            "AWS4-HMAC-SHA256",
            amz_date,
            scope,
            hashlib.sha256(canonical_request.encode("utf-8")).hexdigest(),
        ]
    )

    signature = hmac.new(
        signing_key(secret, date_stamp, region, "s3"),
        string_to_sign.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    hdrs["authorization"] = (
        f"AWS4-HMAC-SHA256 Credential={access}/{scope}, "
        f"SignedHeaders={signed_headers}, Signature={signature}"
    )
    # host не передаём вручную — urllib подставит сам
    hdrs.pop("host", None)

    url = f"{endpoint.rstrip('/')}/{bucket}"
    if key:
        url += "/" + uri_encode(key, "/")
    if canonical_query:
        url += "?" + canonical_query
    return url, hdrs, body


def call(method, endpoint, bucket, key, body, access, secret, region,
         headers=None, query=None):
    url, hdrs, data = build_request(
        method, endpoint, bucket, key, body, access, secret, region, headers, query
    )
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def collect_files():
    out = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if rel.parts[0] in SKIP_DIRS:
            continue
        if path.name in SKIP_FILES or path.name.startswith("."):
            continue
        out.append((rel.as_posix(), path))
    return out


PUBLIC_POLICY = """{{
  "Version": "2012-10-17",
  "Statement": [
    {{
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::{bucket}/*"
    }}
  ]
}}"""

WEBSITE_XML = """<WebsiteConfiguration xmlns="http://s3.amazonaws.com/doc/2006-03-01/">
  <IndexDocument><Suffix>index.html</Suffix></IndexDocument>
  <ErrorDocument><Key>index.html</Key></ErrorDocument>
</WebsiteConfiguration>"""


def main():
    ap = argparse.ArgumentParser(description="Деплой сайта в Selectel Object Storage")
    ap.add_argument("--bucket", required=True, help="имя контейнера (bucket)")
    ap.add_argument("--endpoint", default=os.environ.get("SELECTEL_S3_ENDPOINT", DEFAULT_ENDPOINT))
    ap.add_argument("--region", default=os.environ.get("SELECTEL_S3_REGION", DEFAULT_REGION))
    ap.add_argument("--public", action="store_true", help="разрешить публичное чтение объектов")
    ap.add_argument("--website", action="store_true", help="включить статический сайт (index.html)")
    ap.add_argument("--dry-run", action="store_true", help="только показать, что будет загружено")
    args = ap.parse_args()

    files = collect_files()
    total = sum(p.stat().st_size for _, p in files)
    print(f"файлов: {len(files)}, объём: {total / 1024:.1f} КБ, bucket: {args.bucket}")

    if args.dry_run:
        for rel, p in files:
            ctype = mimetypes.guess_type(rel)[0] or "application/octet-stream"
            print(f"  {rel:32} {p.stat().st_size:>8}  {ctype}")
        print("dry-run: ничего не отправлено")
        return 0

    access = os.environ.get("SELECTEL_S3_ACCESS_KEY")
    secret = os.environ.get("SELECTEL_S3_SECRET_KEY")
    if not access or not secret:
        print(
            "нет кредов: задайте SELECTEL_S3_ACCESS_KEY и SELECTEL_S3_SECRET_KEY\n"
            "(Selectel → Object Storage → Сервисные пользователи → ключи доступа)",
            file=sys.stderr,
        )
        return 2

    failed = 0
    for rel, path in files:
        body = path.read_bytes()
        ctype = mimetypes.guess_type(rel)[0] or "application/octet-stream"
        ext = Path(rel).suffix.lower()
        headers = {
            "content-type": ctype,
            "cache-control": CACHE.get(ext, "public, max-age=3600"),
        }
        status, resp = call(
            "PUT", args.endpoint, args.bucket, rel, body, access, secret, args.region, headers
        )
        mark = "ok" if 200 <= status < 300 else "FAIL"
        if mark == "FAIL":
            failed += 1
        print(f"  [{mark}] {status} {rel} ({len(body)} B) {resp[:120].decode('utf-8', 'replace')}")

    if args.public:
        policy = PUBLIC_POLICY.format(bucket=args.bucket).encode("utf-8")
        status, resp = call(
            "PUT", args.endpoint, args.bucket, None, policy, access, secret, args.region,
            {"content-type": "application/json"}, {"policy": ""},
        )
        print(f"policy: {status} {resp[:200].decode('utf-8', 'replace')}")

    if args.website:
        status, resp = call(
            "PUT", args.endpoint, args.bucket, None, WEBSITE_XML.encode("utf-8"),
            access, secret, args.region, {"content-type": "application/xml"}, {"website": ""},
        )
        print(f"website: {status} {resp[:200].decode('utf-8', 'replace')}")

    print(f"готово, ошибок: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
