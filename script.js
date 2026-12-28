function initializeGallery() {
  const gallery = document.querySelector('.gallery');
  const viewer = document.querySelector('#gallery-viewer');
  if (!gallery || !viewer) return;
  const photos = [...gallery.querySelectorAll('.gallery-photo')];
  const image = viewer.querySelector('img');
  const caption = viewer.querySelector('figcaption');
  const count = viewer.querySelector('[data-photo-count]');
  let selected = 0;
  let opener;
  function displayPhoto(index) {
    selected = (index + photos.length) % photos.length;
    const source = photos[selected].querySelector('img');
    image.src = source.src;
    image.alt = source.alt;
    caption.textContent = source.alt;
    count.textContent = `Photo ${selected + 1} of ${photos.length}`;
  }
  gallery.addEventListener('click', event => {
    const photo = event.target.closest('.gallery-photo');
    if (!photo || !gallery.contains(photo)) return;
    event.preventDefault();
    opener = photo;
    displayPhoto(photos.indexOf(photo));
    viewer.showModal();
  });
  viewer.querySelector('[data-photo-close]').addEventListener('click', () => viewer.close());
  viewer.querySelector('[data-photo-prev]').addEventListener('click', () => displayPhoto(selected - 1));
  viewer.querySelector('[data-photo-next]').addEventListener('click', () => displayPhoto(selected + 1));
  viewer.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      displayPhoto(selected + (event.key === 'ArrowRight' ? 1 : -1));
    }
  });
  viewer.addEventListener('click', event => {
    if (event.target === viewer) {
      const box = viewer.getBoundingClientRect();
      if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) viewer.close();
    }
  });
  viewer.addEventListener('close', () => {
    image.removeAttribute('src');
    if (opener?.isConnected) opener.focus({ preventScroll: true });
  });
}

function initializePage() {
initializeGallery();
const enquiryForm = document.querySelector('#enquiry-form');
if (enquiryForm) {
const typeSelect = document.querySelector('#enquiry-type');
const courseSelect = document.querySelector('#course-select');
const params = new URLSearchParams(window.location.search);
const requestedType = params.get('type');
const requestedCourse = params.get('course') === 'hybrid' ? 'bengali' : params.get('course');
if (['lesson', 'performance', 'other'].includes(requestedType)) typeSelect.value = requestedType;
if (['classical', 'bollywood', 'bengali', 'guidance'].includes(requestedCourse)) courseSelect.value = requestedCourse;
const status = document.querySelector('#enquiry-status');
const submit = document.querySelector('#send-enquiry');
const enquiryRecipients = {
  performance: 'performance@aninditamusic.com',
  lesson: 'lesson@aninditamusic.com',
  other: 'info@aninditamusic.com',
};
function updateEnquiryType() {
  const type = typeSelect.value;
  const emailLink = document.querySelector('#enquiry-email');
  emailLink.href = `mailto:${enquiryRecipients[type]}`;
  emailLink.textContent = enquiryRecipients[type];
  enquiryForm.querySelectorAll('[data-enquiry-fields]').forEach(fieldset => {
    fieldset.hidden = fieldset.dataset.enquiryFields !== type;
    fieldset.disabled = fieldset.hidden;
  });
  document.querySelector('#message-label').textContent = {
    performance: 'Tell us about your event',
    lesson: 'Learning goals and any questions',
    other: 'Your message',
  }[type];
  const url = new URL(location.href);
  url.searchParams.set('type', type);
  if (type !== 'lesson') url.searchParams.delete('course');
  history.replaceState({}, '', url);
  status.textContent = '';
}
typeSelect.addEventListener('change', updateEnquiryType);
updateEnquiryType();
enquiryForm.addEventListener('submit', async event => {
  event.preventDefault();
  if (submit.disabled) return;
  const data = Object.fromEntries(new FormData(enquiryForm));
  const recipient = enquiryRecipients[data.type];
  submit.disabled = true;
  typeSelect.disabled = true;
  submit.textContent = 'Sending...';
  status.textContent = 'Sending your enquiry...';
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 60000);
  try {
    const response = await fetch(enquiryForm.action, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
      signal: controller.signal,
    });
    const result = await response.json();
    if (response.status === 503) {
      status.textContent = `Online sending is not configured yet. Your entries are preserved. Please email ${recipient} directly.`;
      return;
    }
    if (!response.ok || !result.ok) throw new Error('Email delivery is unavailable.');
    enquiryForm.reset();
    typeSelect.value = data.type;
    updateEnquiryType();
    status.textContent = 'Your enquiry has been sent to Anindita. Thank you for getting in touch.';
  } catch (error) {
    status.textContent = error.name === 'AbortError'
      ? `Delivery could not be confirmed. Your entries are preserved. Please email ${recipient} rather than resending immediately.`
      : `Your enquiry could not be sent. Your entries are preserved. Please try again or email ${recipient}.`;
  } finally {
    clearTimeout(timeout);
    submit.disabled = false;
    typeSelect.disabled = false;
    submit.textContent = 'Send enquiry \u2197';
  }
});
}
  const currentPage = location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.header-inner nav a').forEach(link => {
    const destination = new URL(link.href).pathname.split('/').pop();
    const active = destination === currentPage || currentPage.startsWith('curriculum-') && destination === 'teaching.html';
    if (active) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  });
}
initializePage();

// Players stay outside the changing page content during internal navigation.
const playerPanel = document.querySelector('#album-player');
const playerToggle = document.querySelector('#player-toggle');
const spotifyPlayer = document.querySelector('#spotify-player');
const youtubePlayer = document.querySelector('#youtube-player');
const musicSource = document.querySelector('#music-source');
const playerClose = document.querySelector('#player-close');
function updateMusicSource() {
  const youtube = musicSource.value === 'youtube';
  const activePlayer = youtube ? youtubePlayer : spotifyPlayer;
  const inactivePlayer = youtube ? spotifyPlayer : youtubePlayer;
  // Unload the other source to prevent simultaneous playback.
  inactivePlayer.removeAttribute('src');
  document.querySelector('#spotify-content').hidden = youtube;
  document.querySelector('#youtube-content').hidden = !youtube;
  document.querySelector('#player-title').textContent = youtube ? 'Selected performances' : 'Bhalobasha Dilam Chuti';
  playerClose.setAttribute('aria-label', youtube ? 'Close player and stop video' : 'Hide album player; playback continues');
  if (!playerPanel.hidden && !activePlayer.hasAttribute('src')) activePlayer.src = activePlayer.dataset.src;
}
function showPlayer(open) {
  playerPanel.hidden = !open;
  playerToggle.setAttribute('aria-expanded', String(open));
  playerToggle.querySelector('span:nth-child(2)').textContent = open ? 'Close music player' : 'Listen to the music';
  if (open) {
    updateMusicSource();
    document.querySelector('#player-title').focus({ preventScroll: true });
  } else {
    // YouTube playback ends when its video is hidden.
    youtubePlayer.removeAttribute('src');
    playerToggle.focus({ preventScroll: true });
  }
}
playerToggle.querySelector('span:nth-child(2)').textContent = 'Listen to the music';
musicSource.addEventListener('change', updateMusicSource);
playerToggle.addEventListener('click', () => showPlayer(playerPanel.hidden));
playerClose.addEventListener('click', () => showPlayer(false));
document.addEventListener('click', event => {
  const trigger = event.target.closest('[data-player-open]');
  if (!trigger) return;
  if (trigger.textContent.toLowerCase().includes('album')) musicSource.value = 'spotify';
  showPlayer(true);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && !playerPanel.hidden && !document.querySelector('#gallery-viewer')?.open) showPlayer(false);
});

// Real HTML pages remain directly accessible. Enhanced navigation keeps music
// playing while changing pages, without reloading the Spotify iframe.
let navigationController;
async function navigateTo(url, push = true) {
  if (navigationController) navigationController.abort();
  const controller = new AbortController();
  navigationController = controller;
  const main = document.querySelector('main');
  main.setAttribute('aria-busy', 'true');
  try {
    const response = await fetch(url.href, { signal: controller.signal, cache: 'no-store' });
    if (!response.ok) throw new Error('Page could not be loaded');
    const nextDocument = new DOMParser().parseFromString(await response.text(), 'text/html');
    const nextMain = nextDocument.querySelector('main');
    if (!nextMain) throw new Error('Missing page content');
    if (controller.signal.aborted) return;
    if (push) history.pushState({}, '', url.href);
    document.title = nextDocument.title;
    const description = document.querySelector('meta[name="description"]');
    if (description) description.content = nextDocument.querySelector('meta[name="description"]')?.content || '';
    main.replaceWith(document.importNode(nextMain, true));
    initializePage();
    const heading = document.querySelector('main h1');
    if (heading) {
      heading.setAttribute('tabindex', '-1');
      heading.focus({ preventScroll: true });
    }
    const target = url.hash ? document.getElementById(decodeURIComponent(url.hash.slice(1))) : null;
    if (target) target.scrollIntoView({ behavior: 'instant', block: 'start' });
    else window.scrollTo({ top: 0, behavior: 'instant' });
    document.querySelector('#navigation-status').textContent = document.title + ' loaded.';
  } catch (error) {
    if (error.name !== 'AbortError') window.location.assign(url.href);
  } finally {
    if (navigationController === controller) {
      document.querySelector('main').removeAttribute('aria-busy');
      navigationController = null;
    }
  }
}
document.addEventListener('click', event => {
  const link = event.target.closest('a[href]');
  if (!link || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || link.target || link.hasAttribute('download')) return;
  const url = new URL(link.href, location.href);
  if (url.origin !== location.origin || !['http:', 'https:'].includes(url.protocol) || !(url.pathname.endsWith('.html') || url.pathname.endsWith('/'))) return;
  if (url.pathname === location.pathname && url.search === location.search) return;
  event.preventDefault();
  navigateTo(url);
});
window.addEventListener('popstate', () => navigateTo(new URL(location.href), false));
