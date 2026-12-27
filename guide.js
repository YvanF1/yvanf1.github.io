'use strict';

(() => {
  const platformKey = 'lotoexpert-site-platform';
  const languageKey = 'lotoexpert-site-language';
  const narrowViewport = matchMedia('(max-width: 650px)');
  const rootPrefix = document.documentElement.dataset.root ?? '';
  const guideSlug = document.documentElement.dataset.guideSlug ?? '';
  const languageSelect = document.querySelector('#language');
  const platformButtons = [...document.querySelectorAll('[data-platform]')];
  const lightbox = document.querySelector('#lightbox');
  const lightboxTitle = document.querySelector('#lightbox-title');
  const lightboxImage = document.querySelector('#lightbox-image');

  function validPlatform(value) {
    return value === 'android' || value === 'windows' ? value : null;
  }

  function initialPlatform() {
    const fromUrl = validPlatform(new URLSearchParams(location.search).get('platform')?.toLowerCase());
    if (fromUrl) {
      try { localStorage.setItem(platformKey, fromUrl); } catch {}
      return fromUrl;
    }
    try {
      const saved = validPlatform(localStorage.getItem(platformKey));
      if (saved) return saved;
    } catch {}
    return narrowViewport.matches ? 'android' : 'windows';
  }

  let currentPlatform = initialPlatform();

  function applyPlatform(platform, persist = false) {
    currentPlatform = platform;
    if (persist) {
      try { localStorage.setItem(platformKey, platform); } catch {}
    }
    document.documentElement.dataset.activePlatform = platform;

    for (const button of platformButtons) {
      button.setAttribute('aria-pressed', String(button.dataset.platform === platform));
      button.disabled = false;
    }

    for (const figure of document.querySelectorAll('.guide-shot')) {
      figure.dataset.platformView = platform;
      const img = figure.querySelector('img');
      if (!img) continue;
      const nextSrc = platform === 'windows' ? img.dataset.srcWindows : img.dataset.srcAndroid;
      const nextW = platform === 'windows' ? img.dataset.wWindows : img.dataset.wAndroid;
      const nextH = platform === 'windows' ? img.dataset.hWindows : img.dataset.hAndroid;
      if (nextSrc && img.getAttribute('src') !== nextSrc) {
        img.src = nextSrc;
      }
      if (nextW && nextH) {
        img.width = Number(nextW);
        img.height = Number(nextH);
      }
      for (const pin of figure.querySelectorAll('.guide-pin')) {
        const coords = platform === 'windows' ? pin.dataset.pinWindows : pin.dataset.pinAndroid;
        if (coords) {
          const [px, py] = coords.split(',');
          pin.style.left = px + '%';
          pin.style.top = py + '%';
          pin.hidden = false;
        } else {
          pin.hidden = true;
        }
      }
    }

    for (const cfig of document.querySelectorAll('.guide-catalog-shot')) {
      cfig.dataset.platformView = platform;
      const img = cfig.querySelector('img[data-src-android]');
      if (!img) continue;
      const nextSrc = platform === 'windows' ? img.dataset.srcWindows : img.dataset.srcAndroid;
      const nextW = platform === 'windows' ? img.dataset.wWindows : img.dataset.wAndroid;
      const nextH = platform === 'windows' ? img.dataset.hWindows : img.dataset.hAndroid;
      if (nextSrc && img.getAttribute('src') !== nextSrc) {
        img.src = nextSrc;
      }
      if (nextW && nextH) {
        img.width = Number(nextW);
        img.height = Number(nextH);
      }
    }

    for (const el of document.querySelectorAll('[data-platform-only]')) {
      const shouldHide = el.dataset.platformOnly !== platform;
      el.hidden = shouldHide;
      el.style.display = shouldHide ? 'none' : '';
    }

    // Keep internal guide links carrying the explicit platform only if user set one via URL/click
    if (persist) {
      const url = new URL(location.href);
      url.searchParams.set('platform', platform);
      history.replaceState(null, '', url.pathname + url.search + url.hash);
    }
  }

  for (const button of platformButtons) {
    button.addEventListener('click', () => {
      const target = validPlatform(button.dataset.platform);
      if (target) applyPlatform(target, true);
    });
  }

  if (languageSelect) {
    languageSelect.addEventListener('change', () => {
      const locale = languageSelect.value;
      const lang2 = locale.split('-')[0];
      try { localStorage.setItem(languageKey, locale); } catch {}
      const rel = guideSlug ? `guide/${guideSlug}/` : 'guide/';
      const targetPath = locale === 'fr-FR' ? `${rootPrefix}${rel}` : `${rootPrefix}${lang2}/${rel}`;
      const targetUrl = new URL(targetPath, location.href);
      targetUrl.searchParams.set('platform', currentPlatform);
      location.assign(targetUrl.href);
    });
    languageSelect.disabled = false;
  }

  document.addEventListener('click', event => {
    const trigger = event.target.closest('.guide-shot-trigger');
    if (!trigger || !lightbox || !lightboxImage || !lightboxTitle) return;
    const img = trigger.querySelector('img');
    if (!img) return;
    const figure = trigger.closest('.guide-shot');
    lightbox.dataset.platformView = figure?.dataset.platformView ?? currentPlatform;
    lightboxTitle.textContent = img.alt;
    lightboxImage.src = img.currentSrc || img.src;
    lightboxImage.alt = img.alt;
    lightbox.showModal();
  });

  if (lightbox) {
    lightbox.addEventListener('click', event => {
      if (event.target === lightbox) lightbox.close();
    });
  }

  applyPlatform(currentPlatform, false);
})();
