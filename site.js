'use strict';

const labels = ['skip', 'language', 'screens', 'about', 'guide', 'screensTitle', 'aboutTitle',
  'generator', 'statistics', 'results', 'support', 'privacy', 'terms', 'close'];

const interfaceCopy = {
  'fr-FR': ['Aller au contenu', 'Langue', 'Captures', 'À propos', 'Guide', 'Captures d’écran', 'À propos de LotoExpert', 'Générateur de grilles', 'Statistiques', 'Vérification des grilles', 'Assistance', 'Confidentialité', 'Conditions d’utilisation', 'Fermer'],
  'cs-CZ': ['Přejít na obsah', 'Jazyk', 'Snímky', 'O aplikaci', 'Návod', 'Snímky obrazovky', 'O aplikaci LotoExpert', 'Generátor kombinací', 'Statistiky', 'Kontrola kombinací', 'Podpora', 'Ochrana soukromí', 'Podmínky použití', 'Zavřít'],
  'da-DK': ['Gå til indhold', 'Sprog', 'Skærmbilleder', 'Om appen', 'Guide', 'Skærmbilleder', 'Om LotoExpert', 'Talkombinationer', 'Statistik', 'Kontrol af rækker', 'Support', 'Privatliv', 'Brugsvilkår', 'Luk'],
  'de-DE': ['Zum Inhalt', 'Sprache', 'Screenshots', 'Über die App', 'Anleitung', 'Screenshots', 'Über LotoExpert', 'Zahlengenerator', 'Statistiken', 'Tipps prüfen', 'Support', 'Datenschutz', 'Nutzungsbedingungen', 'Schließen'],
  'en-GB': ['Skip to content', 'Language', 'Screenshots', 'About', 'Guide', 'Screenshots', 'About LotoExpert', 'Number generator', 'Statistics', 'Check combinations', 'Support', 'Privacy', 'Terms of use', 'Close'],
  'es-ES': ['Ir al contenido', 'Idioma', 'Capturas', 'Acerca de', 'Guía', 'Capturas de pantalla', 'Acerca de LotoExpert', 'Generador de combinaciones', 'Estadísticas', 'Comprobar combinaciones', 'Asistencia', 'Privacidad', 'Condiciones de uso', 'Cerrar'],
  'hu-HU': ['Ugrás a tartalomhoz', 'Nyelv', 'Képernyőképek', 'Névjegy', 'Útmutató', 'Képernyőképek', 'A LotoExpertről', 'Kombinációgenerátor', 'Statisztikák', 'Kombinációk ellenőrzése', 'Támogatás', 'Adatvédelem', 'Felhasználási feltételek', 'Bezárás'],
  'is-IS': ['Fara í efni', 'Tungumál', 'Skjámyndir', 'Um forritið', 'Leiðbeiningar', 'Skjámyndir', 'Um LotoExpert', 'Talnasamsetningar', 'Tölfræði', 'Athuga talnasamsetningar', 'Aðstoð', 'Persónuvernd', 'Notkunarskilmálar', 'Loka'],
  'it-IT': ['Vai al contenuto', 'Lingua', 'Schermate', 'Informazioni', 'Guida', 'Schermate dell’app', 'Informazioni su LotoExpert', 'Generatore di combinazioni', 'Statistiche', 'Verifica delle combinazioni', 'Assistenza', 'Privacy', 'Condizioni d’uso', 'Chiudi'],
  'no-NO': ['Gå til innhold', 'Språk', 'Skjermbilder', 'Om appen', 'Guide', 'Skjermbilder', 'Om LotoExpert', 'Tallgenerator', 'Statistikk', 'Kontroll av rekker', 'Brukerstøtte', 'Personvern', 'Bruksvilkår', 'Lukk'],
  'pl-PL': ['Przejdź do treści', 'Język', 'Zrzuty ekranu', 'O aplikacji', 'Poradnik', 'Zrzuty ekranu', 'O aplikacji LotoExpert', 'Generator kombinacji', 'Statystyki', 'Sprawdzanie kombinacji', 'Pomoc', 'Prywatność', 'Warunki korzystania', 'Zamknij'],
  'pt-PT': ['Saltar para o conteúdo', 'Idioma', 'Capturas', 'Sobre', 'Guia', 'Capturas de ecrã', 'Sobre o LotoExpert', 'Gerador de combinações', 'Estatísticas', 'Verificar combinações', 'Apoio', 'Privacidade', 'Termos de utilização', 'Fechar'],
  'sv-SE': ['Hoppa till innehållet', 'Språk', 'Skärmbilder', 'Om appen', 'Guide', 'Skärmbilder', 'Om LotoExpert', 'Nummergenerator', 'Statistik', 'Kontroll av rader', 'Support', 'Integritet', 'Användarvillkor', 'Stäng'],
};

const languageSelect = document.querySelector('#language');
const titleSuffix = document.querySelector('#subtitle');
const summary = document.querySelector('#summary');
const description = document.querySelector('#description');
const descriptionMeta = document.querySelector('meta[name="description"]');
const desktop = document.querySelector('#hero-desktop');
const phone = document.querySelector('#hero-phone');
const poster = document.querySelector('#about-poster');
const posterTrigger = document.querySelector('.poster-trigger');
const gallery = document.querySelector('#screens-grid');
const platformButtons = [...document.querySelectorAll('[data-platform]')];
const narrowViewport = matchMedia('(max-width: 650px)');
const galleryShots = {
  android: [
    ['home', 'home'], ['generator', 'generator'], ['generated', 'generated'],
    ['statistics', 'statistics'], ['draws', 'draws'], ['tickets', 'tickets'],
    ['results', 'results'], ['settings', 'settings'],
  ],
  windows: [
    ['desktop', 'home'], ['win-generator', 'generator'], ['win-statistics', 'statistics'],
    ['win-draws', 'draws'], ['win-tickets', 'tickets'], ['win-results', 'results'],
    ['win-settings', 'settings'],
  ],
};
const galleryLabels = ['home', 'generated', 'draws', 'tickets', 'settings'];
const galleryCopy = {
  'fr-FR': ['Accueil', 'Grilles générées', 'Historique des tirages', 'Mes tickets', 'Paramètres'],
  'cs-CZ': ['Úvodní obrazovka', 'Vygenerované kombinace', 'Historie losování', 'Moje tikety', 'Nastavení'],
  'da-DK': ['Startside', 'Genererede rækker', 'Trækningshistorik', 'Mine kuponer', 'Indstillinger'],
  'de-DE': ['Startseite', 'Generierte Tipps', 'Ziehungsverlauf', 'Meine Spielscheine', 'Einstellungen'],
  'en-GB': ['Home', 'Generated combinations', 'Draw history', 'My tickets', 'Settings'],
  'es-ES': ['Inicio', 'Combinaciones generadas', 'Historial de sorteos', 'Mis boletos', 'Ajustes'],
  'hu-HU': ['Kezdőlap', 'Létrehozott kombinációk', 'Sorsolási előzmények', 'Saját szelvények', 'Beállítások'],
  'is-IS': ['Heimaskjár', 'Myndaðar talnasamsetningar', 'Saga útdrátta', 'Miðarnir mínir', 'Stillingar'],
  'it-IT': ['Schermata iniziale', 'Combinazioni generate', 'Storico delle estrazioni', 'Le mie schedine', 'Impostazioni'],
  'no-NO': ['Startside', 'Genererte rekker', 'Trekningshistorikk', 'Mine kuponger', 'Innstillinger'],
  'pl-PL': ['Ekran główny', 'Wygenerowane kombinacje', 'Historia losowań', 'Moje kupony', 'Ustawienia'],
  'pt-PT': ['Ecrã inicial', 'Combinações geradas', 'Histórico de sorteios', 'Os meus boletins', 'Definições'],
  'sv-SE': ['Startsida', 'Genererade rader', 'Dragningshistorik', 'Mina kuponger', 'Inställningar'],
};
const platformStorageKey = 'lotoexpert-site-platform';
let selectedPlatform = (() => {
  const fromUrl = new URLSearchParams(location.search).get('platform')?.toLowerCase();
  if (fromUrl === 'android' || fromUrl === 'windows') return fromUrl;
  try {
    const saved = localStorage.getItem(platformStorageKey);
    if (saved === 'android' || saved === 'windows') return saved;
  } catch {}
  return undefined;
})();
const lightbox = document.querySelector('#lightbox');
const lightboxTitle = document.querySelector('#lightbox-title');
const lightboxImage = document.querySelector('#lightbox-image');
const storageKey = 'lotoexpert-site-language';
const rootPrefix = document.documentElement.dataset.root ?? '';

function supportedLocale(language) {
  if (Object.hasOwn(interfaceCopy, language)) return language;
  const base = language?.toLowerCase().split('-')[0];
  const normalized = ['nb', 'nn'].includes(base) ? 'no' : base;
  return Object.keys(interfaceCopy).find(locale => locale.split('-')[0] === normalized);
}

const pageLocale = supportedLocale(document.documentElement.dataset.pageLocale);

function initialLocale() {
  const requested = supportedLocale(new URLSearchParams(location.search).get('lang'));
  if (requested) return requested;
  if (pageLocale) return pageLocale;
  try {
    const saved = supportedLocale(localStorage.getItem(storageKey));
    if (saved) return saved;
  } catch {
    // Local storage may be unavailable when the preview is opened from disk.
  }
  return (navigator.languages ?? []).map(supportedLocale).find(Boolean) ?? 'en-GB';
}

function makeDescription(rawDescription) {
  const content = document.createDocumentFragment();
  for (const block of rawDescription.replace(/\r\n/g, '\n').trim().split(/\n{2,}/)) {
    const lines = block.split('\n');
    let list;
    for (const line of lines) {
      if (line.startsWith('• ')) {
        if (!list) {
          list = document.createElement('ul');
          content.append(list);
        }
        const item = document.createElement('li');
        item.textContent = line.slice(2);
        list.append(item);
        continue;
      }
      list = null;
      const text = line.trim();
      const heading = text.length < 120 && text === text.toUpperCase() && text !== text.toLowerCase();
      const element = document.createElement(heading ? 'h3' : 'p');
      element.textContent = line;
      content.append(element);
    }
  }
  description.replaceChildren(content);
}

function updateGallery(locale) {
  const platform = selectedPlatform ?? (narrowViewport.matches ? 'android' : 'windows');
  const windows = platform === 'windows';
  const copy = Object.fromEntries(labels.map((key, index) => [key, interfaceCopy[locale][index]]));
  galleryLabels.forEach((label, index) => { copy[label] = galleryCopy[locale][index]; });
  gallery.dataset.platformView = platform;
  for (const button of platformButtons) {
    button.setAttribute('aria-pressed', String(button.dataset.platform === platform));
    button.disabled = false;
  }

  const cards = galleryShots[platform].map(([file, label]) => {
    const card = document.createElement('figure');
    card.className = 'screen-card';
    const caption = document.createElement('figcaption');
    caption.textContent = copy[label];
    const button = document.createElement('button');
    button.className = 'screen-trigger';
    button.type = 'button';
    button.setAttribute('aria-haspopup', 'dialog');

    const image = document.createElement('img');
    image.width = windows ? 1280 : 504;
    image.height = windows ? 720 : 974;
    image.loading = 'lazy';
    image.decoding = 'async';
    image.alt = copy[label];
    image.src = rootPrefix + 'assets/' + locale.split('-')[0] + '/' + file + '.webp';
    const zoom = document.createElement('span');
    zoom.className = 'zoom';
    zoom.setAttribute('aria-hidden', 'true');

    button.append(image, zoom);
    card.append(caption, button);
    return card;
  });
  gallery.replaceChildren(...cards);
}

function updateLocale(locale) {
  const listing = lotoExpertStoreCopy[locale];
  const copy = Object.fromEntries(labels.map((key, index) => [key, interfaceCopy[locale][index]]));
  const assetPath = `${rootPrefix}assets/${locale.split('-')[0]}/`;
  document.documentElement.lang = locale;
  document.title = listing.name;
  descriptionMeta.content = listing.short;
  languageSelect.value = locale;
  titleSuffix.textContent = listing.name.replace(/^LotoExpert:\s*/i, '');
  summary.textContent = listing.short;
  makeDescription(listing.description);

  for (const element of document.querySelectorAll('[data-copy]')) {
    element.textContent = copy[element.dataset.copy];
  }

  desktop.src = assetPath + 'desktop.webp';
  phone.src = assetPath + 'home.webp';
  if (poster) {
    poster.src = assetPath + 'poster.webp';
    poster.alt = listing.name;
  }
  for (const link of document.querySelectorAll('[data-legal]')) {
    const directory = locale === 'fr-FR' ? '' : 'legal/' + locale + '/';
    link.href = rootPrefix + directory + link.dataset.legal + '.html';
  }
  for (const link of document.querySelectorAll('[data-guide-link]')) {
    const directory = locale === 'fr-FR' ? '' : locale.split('-')[0] + '/';
    link.href = rootPrefix + directory + 'guide/';
  }
  updateGallery(locale);
}

languageSelect.addEventListener('change', () => {
  const locale = languageSelect.value;
  try {
    localStorage.setItem(storageKey, locale);
  } catch {
    // The selection still works for the current page.
  }
  if (location.protocol !== 'file:') {
    const targetPath = locale === 'fr-FR' ? (rootPrefix || './') : rootPrefix + locale.split('-')[0] + '/';
    const targetUrl = new URL(targetPath, location.href);
    if (targetUrl.pathname !== location.pathname || location.search) {
      location.assign(targetUrl.href);
      return;
    }
  }
  updateLocale(locale);
});

for (const button of platformButtons) {
  button.addEventListener('click', () => {
    selectedPlatform = button.dataset.platform;
    try { localStorage.setItem(platformStorageKey, selectedPlatform); } catch {}
    updateGallery(languageSelect.value);
  });
}
narrowViewport.addEventListener('change', () => {
  if (!selectedPlatform && !lightbox.open) updateGallery(languageSelect.value);
});

if (posterTrigger && poster) {
  posterTrigger.addEventListener('click', () => {
    lightbox.dataset.platformView = 'android';
    lightboxTitle.textContent = poster.alt;
    lightboxImage.src = poster.src;
    lightboxImage.alt = poster.alt;
    lightbox.showModal();
  });
}
gallery.addEventListener('click', event => {
  const button = event.target.closest('.screen-trigger');
  if (!button) return;
  const image = button.querySelector('img');
  lightbox.dataset.platformView = gallery.dataset.platformView;
  lightboxTitle.textContent = image.alt;
  lightboxImage.src = image.src;
  lightboxImage.alt = image.alt;
  lightbox.showModal();
});
lightbox.addEventListener('close', () => {
  const autoPlatform = narrowViewport.matches ? 'android' : 'windows';
  if (!selectedPlatform && gallery.dataset.platformView !== autoPlatform) updateGallery(languageSelect.value);
});
lightbox.addEventListener('click', event => {
  if (event.target === lightbox) lightbox.close();
});

updateLocale(initialLocale());
languageSelect.disabled = false;

