// Ajouté à l'interface de la TV virtuelle : ce que l'ordinateur ferait lui-même (volume, souris du téléphone), et un
// message clair pour ce qui n'existe que sur une vraie installation.
(() => {
  const prises = new Set();
  const recevoir = (m) => prises.forEach((p) => p.dispatchEvent(new MessageEvent('message', { data: JSON.stringify(m) })));
  const dire = (text) => recevoir({ type: 'toast', text, icon: 'info' });

  // volume : la TV règle le son de l'ordinateur ; ici, celui des vidéos et des radios de cette page
  let niveau = 1;
  // lecteur officiel de YouTube : une page à part, commandée par son API
  const youtube = () => { const c = document.querySelector('.yt-box iframe'); return c && window.YT?.get?.(c.id); };
  const sons = new Set(), jouer = HTMLMediaElement.prototype.play;
  const regler = (v) => { if (v) { niveau = v.muted ? 0 : v.level / 100; sons.forEach((s) => { s.volume = niveau; }); youtube()?.setVolume?.(niveau * 100); } };
  HTMLMediaElement.prototype.play = function () { sons.add(this); this.volume = niveau; return jouer.call(this); };

  // souris du pavé tactile
  let souris, cache, x = innerWidth / 2, y = innerHeight / 2;
  function pointer(m) {
    if (!souris) {
      souris = document.createElement('div');
      souris.style.cssText = 'position:fixed;z-index:9999;width:1.4rem;height:1.4rem;margin:-.7rem;border-radius:50%;background:#ff8a3d;border:.2rem solid #fff;box-shadow:0 .2rem .8rem rgba(0,0,0,.4);pointer-events:none';
      document.body.append(souris);
    }
    x = Math.max(0, Math.min(innerWidth - 1, x + (m.dx || 0) * innerWidth / 1600)); y = Math.max(0, Math.min(innerHeight - 1, y + (m.dy || 0) * innerWidth / 1600));
    souris.style.left = x + 'px'; souris.style.top = y + 'px'; souris.hidden = false;
    clearTimeout(cache); cache = setTimeout(() => { souris.hidden = true; }, 4000);
    let e = document.elementFromPoint(x, y);
    if (m.click === 1) e?.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, clientX: x, clientY: y }));
    if (m.scroll) { while (e && !(e.scrollHeight > e.clientHeight + 4 && /auto|scroll/.test(getComputedStyle(e).overflowY))) e = e.parentElement; e?.scrollBy(0, -m.scroll * innerHeight / 6); }
  }

  // la page Démo le demande : quelqu'un s'en sert-il encore ? Une vidéo ou une radio en cours compte aussi.
  let geste = Date.now();
  for (const e of ['keydown', 'pointerdown', 'pointermove', 'wheel']) addEventListener(e, () => { geste = Date.now(); }, { capture: true, passive: true });
  window.chablaisActif = () => Date.now() - geste < 5000 || [...sons].some((s) => !s.paused && !s.ended) || [1, 3].includes(youtube()?.getPlayerState?.());

  const Prise = window.WebSocket;
  window.WebSocket = class extends Prise {
    constructor(...a) {
      super(...a);
      prises.add(this);
      this.addEventListener('close', () => prises.delete(this));
      this.addEventListener('message', (e) => {
        const m = JSON.parse(e.data);
        if (m.type === 'mouse') pointer(m);
        if (m.type === 'hello' || m.type === 'volume') regler(m.volume);
      });
    }
  };

  // recopie d'écran : coupée dans la démo, et la TV le dit là où elle s'affiche comme désactivée
  const RECOPIE = "C'est normal : la recopie d'écran est désactivée dans cette démo. Elle marche sur une vraie installation.";
  // RTS et 20 Minutes : coupés aussi, dit de la même façon dans leur application et sur l'accueil
  const TITRES = { 'Play RTS indisponible': 'Play RTS désactivé dans la démo', '20 Minutes indisponible': '20 Minutes désactivé dans la démo' };
  const CARTES = { 'RTS indisponible pour le moment': 'Play RTS', '20 Minutes indisponible pour le moment': '20 Minutes' };
  new MutationObserver(() => {
    // navigateur : l'écran entier est remplacé par le message, avec un bouton pour revenir à l'accueil
    const nav = document.querySelector('.br-home:not([data-coupe])');
    if (nav) {
      nav.dataset.coupe = '';
      nav.innerHTML = `<div class="empty"><div class="t">Navigateur désactivé dans la démo</div><div class="s">C'est normal : le navigateur est désactivé dans cette démo. Il marche sur une vraie installation.</div><button class="btn f primary" data-autofocus><span>Retour à l'accueil</span></button></div>`;
      nav.querySelector('button').addEventListener('click', async () => (await import('/js/core/os.js')).os.home());
    }
    for (const e of document.querySelectorAll('.empty *, .wg-err')) {
      if (e.childElementCount) continue;
      if (TITRES[e.textContent]) e.textContent = TITRES[e.textContent];
      if (CARTES[e.textContent]) e.textContent = `C'est normal : ${CARTES[e.textContent]} est désactivé dans cette démo. Il marche sur une vraie installation.`;
    }
    const carte = document.querySelector('.cs-ico.apple')?.closest('.cs-card'), p = carte?.querySelector(':scope > p.muted');
    if (p && p.textContent !== RECOPIE) p.textContent = RECOPIE;
    for (const b of document.querySelectorAll('.item')) {
      if (!b.textContent.includes("Recopie de l'écran AirPlay")) continue;
      const w = document.createTreeWalker(b, NodeFilter.SHOW_TEXT);
      while (w.nextNode()) if (w.currentNode.data === 'Désactivée') w.currentNode.data = 'Désactivée dans cette démo, c\'est normal';
    }
  }).observe(document.documentElement, { childList: true, subtree: true });

  const TEXTES = ['https://www.youtube.com/t/terms', 'https://policies.google.com/privacy'], ouvrir = window.open.bind(window);
  const demander = window.fetch.bind(window), jamais = new Promise(() => {});
  window.fetch = async (u, o = {}) => {
    if (String(u).startsWith('/api/browser/open')) {
      const { name, url } = JSON.parse(o.body || '{}');
      // les textes à lire avant d'accepter YouTube s'ouvrent vraiment
      if (TEXTES.includes(url)) { ouvrir(url, '_blank', 'noopener'); return jamais; }
      dire(`${name || 'Ce site'} s'ouvre seulement sur une vraie installation`);
      return jamais;                      // sinon l'interface ouvrirait un nouvel onglet
    }
    if (String(u).startsWith('/api/config') && /"airplay":/.test(o.body || '')) {
      dire(RECOPIE);
      return jamais;                      // sinon l'interface annoncerait « Recopie activée »
    }
    const r = await demander(u, o);
    if (r.headers.get('X-Demo')) dire((await r.clone().json()).message);
    return r;
  };
  window.open = () => null;
})();
