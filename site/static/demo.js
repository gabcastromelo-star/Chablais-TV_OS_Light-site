// Page Démo : allumer une TV virtuelle, attendre son tour, la piloter.
const $ = (s) => document.querySelector(s);
const T = $('[data-textes]').dataset, titre = document.title;
const boite = $('.veille'), barre = $('.barre-tv'), tv = $('.tv'), mobile = $('.mobile');
let etat = 'libre', fin = 0, minuterie, enCours = false;
const texte = (s, d) => s.replace(/\{(\w+)\}/g, (_, k) => d[k]);
const duree = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

function cadres(on) {
  document.querySelectorAll('[data-essai] iframe').forEach((c) => c.remove());
  if (!on) return;
  for (const [ou, src, nom] of [[tv, '/ecran', 'TV'], [mobile, '/remote/', T.telecommande]]) {
    const c = document.createElement('iframe');
    c.src = src; c.title = nom; c.allow = 'autoplay; fullscreen';
    ou.append(c);
    c.addEventListener('load', () => { if (ou === tv) c.focus(); else if (c.contentDocument) c.contentDocument.documentElement.style.scrollbarWidth = 'none'; });
  }
}
function montrer(d) {
  const avant = etat;
  etat = d.etat;
  const allumee = etat === 'tv', attend = etat === 'file' || etat === 'demarrage';
  if (allumee !== (avant === 'tv')) cadres(allumee);
  boite.hidden = allumee; barre.hidden = !allumee;
  boite.classList.toggle('demarre', etat === 'demarrage');
  $('[data-allumer]').hidden = attend || etat === 'panne';
  $('[data-quitter]').hidden = etat !== 'file';
  if (allumee) fin = Date.now() + d.reste * 1000;
  let t = T.eteinte, s = '';
  if (etat === 'libre') {
    if (avant === 'tv' || boite.dataset.fin) { boite.dataset.fin = 1; t = T.fin; s = T.merci; }
    else s = d.libres ? texte(T.libres, d) : texte(T.occupee, d);
  } else if (etat === 'file') { t = texte(T.file, d); s = texte(T.attente, { n: Math.max(1, Math.ceil(d.attente / 60)) }); }
  else if (etat === 'demarrage') t = T.demarrage;
  else if (etat === 'plein') s = T.plein;
  else if (etat === 'panne') s = T.panne;
  // réécrire le même texte le ferait relire par les lecteurs d'écran
  for (const [q, x] of [['[data-titre]', t], ['[data-detail]', s]]) if ($(q).textContent !== x) $(q).textContent = x;
  document.title = etat === 'file' ? `(${d.rang}) ${titre}` : allumee && document.hidden && avant !== 'tv' ? T.tour : document.hidden && document.title === T.tour ? T.tour : titre;
}
async function demander(quoi, methode = 'GET') {
  if (enCours && methode === 'GET') return;
  enCours = true;
  clearTimeout(minuterie);
  let d;
  try {
    const r = await fetch('/tv/' + quoi, { method: methode, cache: 'no-store' });
    if (!r.ok) throw 0;
    d = await r.json();
  } catch { d = { etat: 'panne' }; }
  enCours = false;
  if (d.etat && !(d.etat === 'panne' && etat === 'tv')) montrer(d);      // une coupure d'une seconde n'éteint pas la TV
  minuterie = setTimeout(() => demander($('.tv iframe')?.contentWindow.chablaisActif?.() ? 'etat?actif' : 'etat'), etat === 'demarrage' ? 700 : etat === 'libre' || etat === 'panne' ? 10000 : 3000);
}
$('[data-allumer]').addEventListener('click', () => { delete boite.dataset.fin; demander('entrer', 'POST'); });
for (const b of ['[data-quitter]', '[data-eteindre]']) $(b).addEventListener('click', async () => { await demander('quitter', 'POST'); demander('etat'); });
$('[data-plein]').addEventListener('click', () => { const c = $('.tv iframe'); c?.requestFullscreen?.().then(() => c.focus()); });
if (!document.fullscreenEnabled) $('[data-plein]').hidden = true;
document.addEventListener('visibilitychange', () => { if (!document.hidden) { document.title = titre; demander('etat'); } });
// fenêtre fermée ou page quittée : la TV s'éteint tout de suite, et la place va au suivant
window.addEventListener('pagehide', () => { if (etat === 'tv' || etat === 'file' || etat === 'demarrage') { navigator.sendBeacon('/tv/quitter'); clearTimeout(minuterie); } });
window.addEventListener('pageshow', (e) => { if (e.persisted) demander('etat'); });
setInterval(() => { if (etat === 'tv') $('[data-reste]').textContent = duree(Math.max(0, (fin - Date.now()) / 1000)); }, 500);
demander('etat');
