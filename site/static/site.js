// Version, taille et image ISO : tout vient de ce serveur.
const mettre = (s, t) => document.querySelectorAll(s).forEach((e) => { e.textContent = t; });
async function version() {
  let r = null;
  try { const q = await fetch('/code/release.json'); if (q.ok) r = await q.json(); } catch { /* copie pas encore prête */ }
  const pret = !!(r && r.iso);
  if (r && r.version) {
    const mo = `${Math.round(r.taille / 1e6)} ${document.documentElement.lang === 'fr' ? 'Mo' : 'MB'}`;
    mettre('[data-version]', `${r.version} · ${mo}`);
    mettre('[data-v]', r.version);
    mettre('[data-poids]', mo);
    mettre('[data-nom]', r.nom);
    mettre('[data-sha]', r.sha256);
    if (r.date) mettre('[data-date]', new Date(r.date).toLocaleDateString(document.documentElement.lang, { day: 'numeric', month: 'long', year: 'numeric' }));
  }
  document.querySelectorAll('[data-dl]').forEach((d) => {
    const a = d.querySelector('[data-iso]');
    d.querySelector('.attente').hidden = pret;
    if (pret) { a.href = r.iso; a.removeAttribute('aria-disabled'); } else { a.removeAttribute('href'); a.setAttribute('aria-disabled', 'true'); setTimeout(version, 15000); }
  });
}
version();
// Accueil : les images suivantes du défilement arrivent une fois la page affichée (sans défilement, elles ne servent pas).
if (!matchMedia('(prefers-reduced-motion:reduce)').matches) addEventListener('load', () => document.querySelectorAll('img[data-src]').forEach((i) => {
  if (i.dataset.srcset) { i.sizes = i.dataset.sizes; i.srcset = i.dataset.srcset; }
  i.src = i.dataset.src;
}));
// Page Installer en français : le document INSTALL.md tel qu'il est aujourd'hui sur GitHub.
const notice = document.documentElement.lang === 'fr' && document.querySelector('[data-install]');
if (notice) fetch('/code/install.html').then((r) => (r.ok ? r.text() : '')).then((t) => { if (t.startsWith('<div class="md">')) notice.outerHTML = t; }).catch(() => {});
