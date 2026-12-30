// Espace Docs : document venu de la copie GitHub, sommaire de la page, menu repliable au téléphone.
const lg = document.documentElement.lang.slice(0, 2);
const som = document.querySelector('.doc-som details');
const large = matchMedia('(min-width:1201px)');
const bouton = document.querySelector('.doc-nav button');
bouton.addEventListener('click', () => bouton.setAttribute('aria-expanded', bouton.getAttribute('aria-expanded') !== 'true'));

function sommaire() {
  const corps = document.querySelector('.doc-corps');
  let titres = [...corps.querySelectorAll('h2[id]')];
  if (titres.length < 3) titres = [...corps.querySelectorAll('h2[id],h3[id]')];
  if (!titres.length) return;
  const liens = titres.map((t) => {
    const a = document.createElement('a');
    a.href = `#${encodeURIComponent(t.id)}`;
    a.textContent = t.textContent;
    if (t.tagName === 'H3') a.className = 'sous';
    return a;
  });
  som.querySelector('nav').replaceChildren(...liens);
  som.hidden = false;
  const ouvrir = () => { som.open = large.matches; };
  ouvrir();
  large.addEventListener('change', ouvrir);
  liens.forEach((a) => a.addEventListener('click', () => { if (!large.matches) som.open = false; }));
  const suivre = () => {
    const haut = document.querySelector('.barre').offsetHeight + 40;
    let n = titres.findLastIndex((t) => t.getBoundingClientRect().top <= haut);
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) n = titres.length - 1;
    liens.forEach((a, i) => { if (i === Math.max(n, 0)) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
  };
  addEventListener('scroll', suivre, { passive: true });
  suivre();
}

const source = document.querySelector('[data-source]');
const ici = document.querySelector('.doc-nav [aria-current][data-doc]');
if (source && ici) {
  fetch(`/code/doc/${ici.dataset.doc}.html`).then((r) => (r.ok ? r.text() : '')).then((t) => {
    if (!t.startsWith('<div class="md">')) return;
    source.innerHTML = t;
    // un lien vers un autre document reste dans l'espace Docs
    source.querySelectorAll('a[href^="/code/"]').forEach((a) => {
      const u = new URL(a.href);
      const doc = document.querySelector(`.doc-nav [data-doc="${CSS.escape(decodeURIComponent(u.pathname).replace(/^\/code\/f\/|\.html$/g, ''))}"]`);
      if (doc) a.href = doc.hash ? doc.href : doc.href + u.hash;
      else if (!u.pathname.startsWith('/code/raw/')) { u.searchParams.set('l', lg); a.href = u.pathname + u.search + u.hash; }
    });
  }).catch(() => {}).finally(() => {
    sommaire();
    if (location.hash.length > 1) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
  });
} else sommaire();

const copier = document.querySelector('[data-md]');
if (copier) {
  copier.addEventListener('click', async () => {
    try {
      const texte = await fetch(copier.dataset.md).then((r) => r.text());
      if (navigator.clipboard) await navigator.clipboard.writeText(texte);
      else {                                            // site sans HTTPS : l'ancienne méthode
        const zone = Object.assign(document.createElement('textarea'), { value: texte });
        document.body.append(zone); zone.select();
        const ok = document.execCommand('copy');
        zone.remove();
        if (!ok) throw new Error('copie refusée');
      }
      const avant = copier.textContent;
      copier.textContent = copier.dataset.fait;
      setTimeout(() => { copier.textContent = avant; }, 2000);
    } catch { location.href = copier.dataset.md; }      // presse-papiers refusé : on ouvre le texte
  });
}
