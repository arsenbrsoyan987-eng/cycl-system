/* ЦИКЛ СИСТЕМА — интерактив страницы */

(function () {
  'use strict';

  /* ── хедер: фон при скролле ───────────────────────────── */
  const header = document.getElementById('header');
  const onScroll = () => {
    header.classList.toggle('is-stuck', window.scrollY > 40);
  };
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  /* ── мобильное меню ───────────────────────────────────── */
  const burger = document.getElementById('burger');
  const nav = document.getElementById('nav');

  const closeNav = () => {
    nav.classList.remove('is-open');
    burger.classList.remove('is-open');
    burger.setAttribute('aria-expanded', 'false');
    document.body.classList.remove('nav-open');
  };

  burger.addEventListener('click', () => {
    const open = nav.classList.toggle('is-open');
    burger.classList.toggle('is-open', open);
    burger.setAttribute('aria-expanded', String(open));
    document.body.classList.toggle('nav-open', open);
  });

  nav.querySelectorAll('a').forEach((a) => a.addEventListener('click', closeNav));

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeNav();
  });

  // при переходе на десктопную ширину меню должно вернуться в строку шапки
  const desktop = window.matchMedia('(min-width: 1081px)');
  desktop.addEventListener('change', (e) => {
    if (e.matches) closeNav();
  });

  /* ── появление блоков при скролле ─────────────────────── */
  const targets = document.querySelectorAll(
    '.section__head, .goal, .step, .mini, .diag__item, .diag__cta, .price, .coach__photo, .coach__body, .faq__item, .split__left, .split__right, .who__text, .who__needs li, .mission__text'
  );

  if ('IntersectionObserver' in window) {
    targets.forEach((el) => el.classList.add('reveal'));

    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          const el = entry.target;
          const siblings = Array.from(el.parentElement.children).filter((n) =>
            n.classList.contains('reveal')
          );
          const idx = Math.min(siblings.indexOf(el), 6);
          el.style.transitionDelay = idx * 70 + 'ms';
          el.classList.add('is-in');
          io.unobserve(el);
        });
      },
      { rootMargin: '0px 0px -8% 0px', threshold: 0.12 }
    );

    targets.forEach((el) => io.observe(el));
  }

  /* ── форма ────────────────────────────────────────────── */
  const form = document.getElementById('leadForm');
  const ok = document.getElementById('formOk');

  const isPhone = (v) => (v.replace(/\D/g, '') || '').length >= 10;

  form.addEventListener('submit', (e) => {
    e.preventDefault();

    const name = form.elements.name;
    const phone = form.elements.phone;
    let valid = true;

    [name, phone].forEach((input) => input.classList.remove('is-error'));

    if (!name.value.trim()) {
      name.classList.add('is-error');
      valid = false;
    }
    if (!isPhone(phone.value)) {
      phone.classList.add('is-error');
      valid = false;
    }

    if (!valid) {
      (name.classList.contains('is-error') ? name : phone).focus();
      return;
    }

    ok.hidden = false;
    form.querySelector('button[type="submit"]').textContent = 'Заявка отправлена';
    form.reset();

    setTimeout(() => {
      ok.hidden = true;
      form.querySelector('button[type="submit"]').textContent = 'Записаться на диагностику';
    }, 6000);
  });

  /* ── мягкая маска телефона ────────────────────────────── */
  const phoneInput = form.elements.phone;
  phoneInput.addEventListener('input', () => {
    const digits = phoneInput.value.replace(/\D/g, '').slice(0, 11);
    if (!digits) {
      phoneInput.value = '';
      return;
    }
    const d = digits[0] === '8' || digits[0] === '7' ? digits.slice(1) : digits;
    let out = '+7';
    if (d.length) out += ' ' + d.slice(0, 3);
    if (d.length > 3) out += ' ' + d.slice(3, 6);
    if (d.length > 6) out += ' ' + d.slice(6, 8);
    if (d.length > 8) out += ' ' + d.slice(8, 10);
    phoneInput.value = out;
  });
})();
