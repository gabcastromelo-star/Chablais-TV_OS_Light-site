// Menu burger et choix de la langue : un clic à côté, un lien ou Échap referme.
const burger = document.querySelector('.burger');
const langues = document.querySelector('.langues');
const ouvrir = (oui) => { burger.setAttribute('aria-expanded', oui); document.querySelector('.barre').classList.toggle('ouvert', oui); };
// « Ressources » et « Contribuer » : un clic ouvre la petite liste (toujours ouverte dans le menu burger)
const listes = [...document.querySelectorAll('.res button')];
const deplier = (b, oui) => b.setAttribute('aria-expanded', oui);
const ouverte = (b) => b.getAttribute('aria-expanded') === 'true';
for (const b of listes) b.addEventListener('click', () => { const oui = !ouverte(b); listes.forEach((x) => deplier(x, x === b && oui)); });
burger.addEventListener('click', () => ouvrir(burger.getAttribute('aria-expanded') !== 'true'));
document.addEventListener('click', (e) => {
  if (!burger.contains(e.target)) ouvrir(false);
  for (const b of listes) if (!b.contains(e.target)) deplier(b, false);
  if (langues && !langues.contains(e.target)) langues.open = false;
});
document.addEventListener('keydown', (e) => {
  if (e.key !== 'Escape') return;
  if (burger.getAttribute('aria-expanded') === 'true') { ouvrir(false); burger.focus(); }
  for (const b of listes) if (ouverte(b)) { deplier(b, false); b.focus(); }
  if (langues) langues.open = false;
});
// numéro de la dernière version publiée sur GitHub, sous le nom du site
fetch('/code/release.json').then((r) => (r.ok ? r.json() : {})).then(({ version }) => {
  if (!version) return;
  const v = document.createElement('small');
  v.textContent = `v${version}`;
  document.querySelector('.marque').append(v);
}).catch(() => {});
