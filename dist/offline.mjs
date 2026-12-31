const button = document.querySelector('#offline');
const supported = 'serviceWorker' in navigator && window.isSecureContext;

function show(label, disabled = true) {
  button.hidden = false;
  button.disabled = disabled;
  button.textContent = label;
}

function watch(registration) {
  const refresh = () => {
    const installing = registration.installing;
    if (registration.waiting && registration.active) {
      show('Update ready. Close all Signal Lab tabs and reopen.');
    } else if (registration.active) {
      show('Available offline');
    } else if (!installing && !registration.waiting) {
      show('Save offline', false);
    }
  };
  const track = () => {
    registration.installing?.addEventListener('statechange', refresh);
    refresh();
  };
  registration.addEventListener('updatefound', track);
  navigator.serviceWorker.addEventListener('controllerchange',refresh);
  track();
}

if (supported) {
  const scope = new URL('./',location.href).href;
  navigator.serviceWorker.getRegistration(scope).then(reg => {
    if (reg?.scope === scope && reg.active?.scriptURL === scope+'sw.js') watch(reg);
    else show('Save offline',false);
  }).catch(()=>{});
  button.onclick = async () => {
    show('Starting…');
    try { watch(await navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'})); }
    catch { show('Save offline',false); }
  };
}
