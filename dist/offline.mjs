const button = document.querySelector('#offline');
const status = document.querySelector('#offline-status');
const progress = document.querySelector('#download-progress');
const install = document.querySelector('#install');
const tip = document.querySelector('#install-tip');
const standalone = matchMedia('(display-mode: standalone)');
let promptEvent;

function installOptions() {
  const installed = standalone.matches || navigator.standalone;
  install.hidden = installed || !promptEvent;
  tip.hidden = installed || !!promptEvent || !matchMedia('(pointer:coarse)').matches;
}

window.addEventListener('beforeinstallprompt', event => {
  event.preventDefault();
  promptEvent = event;
  installOptions();
});
window.addEventListener('appinstalled', () => {
  promptEvent = null;
  install.hidden = tip.hidden = true;
});
standalone.addEventListener('change', installOptions);
install.onclick = async () => {
  const event = promptEvent;
  promptEvent = null;
  install.hidden = true;
  try { await event.prompt(); } finally { installOptions(); }
};

function show(label, disabled, message='') {
  document.querySelector('#unsave').hidden=label!=='Available offline';
  button.disabled = disabled;
  button.textContent = label;
  status.textContent = message;
  progress.hidden = label !== 'Starting…';
  if (progress.hidden) progress.removeAttribute('value');
}

function failed() {
  show('Save offline', false, 'Download failed. Try again.');
}

const workers = navigator.serviceWorker;
const watched = new WeakSet();
function watch(reg) {
  function refresh() {
    if (reg.waiting && reg.active) {
      show('Available offline', true, 'Update ready. Close all Signal Lab tabs and reopen.');
    } else if (reg.installing || reg.waiting) {
      show('Starting…', true);
    } else if (reg.active) {
      show('Available offline', true);
    } else failed();
  }
  function track() {
    const worker = reg.installing || reg.waiting;
    if (worker && !watched.has(worker)) {
      watched.add(worker);
      worker.addEventListener('statechange', () => {
        if (worker.state === 'redundant' && !reg.active) failed();
        else refresh();
      });
    }
    refresh();
  }
  if (!watched.has(reg)) {
    watched.add(reg);
    reg.addEventListener('updatefound',track);
    workers.addEventListener('controllerchange',refresh);
  }
  track();
}

if (workers && window.isSecureContext) {
  const scope = new URL('./',location.href).href;
  const script = scope+'sw.js';
  workers.addEventListener('message', ({source,data}) => {
    if (source?.scriptURL !== script || data?.type !== 'offline-progress') return;
    progress.max = data.total;
    progress.value = data.done;
  });
  workers.getRegistration(scope).then(reg => {
    if (reg?.scope === scope && (reg.active || reg.installing || reg.waiting)?.scriptURL === script) watch(reg);
    button.closest('.offline-tools').hidden = false;
    installOptions();
  }).catch(()=>{});
  document.querySelector('#unsave').onclick=async()=>{
    try{
      const reg=await workers.getRegistration(scope);
      if(reg?.scope!==scope||reg.active?.scriptURL!==script)return;
      await reg.unregister();
      for(const name of await caches.keys())if(name.startsWith('signal-lab:'+scope+':'))await caches.delete(name);
      show('Save offline',false);
    }catch{show('Available offline',true,'Unavailable');}
  };
  button.onclick = async () => {
    show('Starting…', true);
    try { watch(await workers.register('./sw.js',{updateViaCache:'none'})); }
    catch { failed(); }
  };
}
