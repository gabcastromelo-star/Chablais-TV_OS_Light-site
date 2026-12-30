// Menu burger et choix de la langue : un clic à côté, un lien ou Échap referme.
const burger = document.querySelector('.burger');
const langues = document.querySelector('.langues');
const ouvrir = (oui) => { burger.setAttribute('aria-expanded', oui); document.querySelector('.barre').classList.toggle('ouvert', oui); };
// « Ressources » : un clic ouvre la petite liste (toujours ouverte dans le menu burger)
const res = document.querySelector('.res button');
const deplier = (oui) => { if (res) res.setAttribute('aria-expanded', oui); };
if (res) res.addEventListener('click', () => deplier(res.getAttribute('aria-expanded') !== 'true'));
burger.addEventListener('click', () => ouvrir(burger.getAttribute('aria-expanded') !== 'true'));
document.addEventListener('click', (e) => {
  if (!burger.contains(e.target)) ouvrir(false);
  if (res && !res.contains(e.target)) deplier(false);
  if (langues && !langues.contains(e.target)) langues.open = false;
});
document.addEventListener('keydown', (e) => {
  if (e.key !== 'Escape') return;
  if (burger.getAttribute('aria-expanded') === 'true') { ouvrir(false); burger.focus(); }
  if (res && res.getAttribute('aria-expanded') === 'true') { deplier(false); res.focus(); }
  if (langues) langues.open = false;
});
// numéro de la dernière version publiée sur GitHub, sous le nom du site
fetch('/code/release.json').then((r) => (r.ok ? r.json() : {})).then(({ version }) => {
  if (!version) return;
  const v = document.createElement('small');
  v.textContent = `v${version}`;
  document.querySelector('.marque').append(v);
}).catch(() => {});
