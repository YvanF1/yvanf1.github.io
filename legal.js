'use strict';

const languageSelect = document.querySelector('#legal-language');
languageSelect.addEventListener('change', () => {
  location.assign(languageSelect.value);
});
languageSelect.disabled = false;
