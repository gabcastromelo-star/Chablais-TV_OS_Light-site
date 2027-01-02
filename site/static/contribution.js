// Page Contribution : on cherche un texte de la TV, on propose mieux, on envoie tout d'un coup.
// Les textes viennent de la copie de GitHub ; rien n'est envoyé avant le bouton « Envoyer ».
const f = document.querySelector('.contrib'), d = f.dataset, $ = (i) => document.getElementById(i);
const LANGUES = { fr: 'Français', en: 'English', de: 'Deutsch', it: 'Italiano', es: 'Español', pt: 'Português', nl: 'Nederlands', zh: '中文' };
const PAR_PAGE = 30, MAXIMUM = 50, LONGUEUR = 1500;
const source = (k) => k.replace(/^[^:{}]*::/, '');
const simple = (t) => t.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replace(/[’‘]/g, "'");
const reperes = (t) => (t.match(/\{\w+\}|<\/?b>|<br>/g) || []).sort().join(' ');
const dire = (phrase, n) => phrase.replace('{n}', n);
const el = (nom, props = {}, ...enfants) => { const e = Object.assign(document.createElement(nom), props); e.append(...enfants); return e; };
const textes = {}, brouillons = new Map();          // « langue|clé » -> { l, cle, texte, remarque }
let langue = d.lang, montres = PAR_PAGE, demande = 0;

async function charger(l) {
  const adresse = l === 'en' || l === 'fr' ? 'shell/langues/en.json' : `langues/${l}.json`;
  textes[adresse] ??= fetch('/code/raw/' + adresse).then((r) => { if (!r.ok) throw r.status; return r.json(); }).catch((e) => { delete textes[adresse]; throw e; });
  const t = await textes[adresse];
  return l === 'fr' ? Object.fromEntries(Object.keys(t).map((k) => [k, source(k)])) : t;
}
const valables = () => [...brouillons.values()].filter((b) => b.texte.trim() && b.texte.trim() !== b.avant && !probleme(b));
const probleme = (b) => (b.texte.trim() && reperes(b.texte) !== reperes(b.avant) ? `${d.garder} ${reperes(b.avant) || '–'}` : b.texte.length > LONGUEUR ? d.long : '');

function compter() {
  const n = valables().length, faux = [...brouillons.values()].some(probleme);
  $('k-pretes').textContent = n ? dire(d.pretes, n) : '';
  $('k-envoyer').disabled = !n || faux || n > MAXIMUM;
}

function ligne(cle, avant, anglais, numero) {
  const id = `${langue}|${cle}`, zone = el('div'), html = { en: 'en', zh: 'zh-Hans' }[langue] || langue;
  const texte = (code, nom, t) => el('p', { lang: code }, el('small', { lang: d.lang, textContent: nom }), t);
  const li = el('li', {}, el('div', { className: 'vus' }, el('b', { className: 'numero', textContent: `#${numero}` }), texte('fr', LANGUES.fr, source(cle)),
    ...(langue !== 'fr' && langue !== 'en' && anglais ? [texte('en', LANGUES.en, anglais)] : []),
    ...(langue !== 'fr' ? [texte(html, LANGUES[langue], avant)] : [])), zone);
  const fermer = (rendre) => {
    brouillons.delete(id); li.classList.remove('ouvert');
    const b = el('button', { type: 'button', className: 'btn clair', textContent: d.corriger });
    b.setAttribute('aria-label', `${d.corriger} #${numero} : ${avant}`);
    b.onclick = () => ouvrir(true);
    zone.replaceChildren(b); compter();
    if (rendre) b.focus();
  };
  const ouvrir = (viser) => {
    const b = brouillons.get(id) || { l: langue, cle, avant, texte: avant, remarque: '' };
    brouillons.set(id, b); li.classList.add('ouvert');
    const alerte = el('p', { className: 'alerte', role: 'alert' });
    const champ = el('textarea', { rows: Math.min(6, 1 + Math.ceil(avant.length / 60)), value: b.texte, lang: html, maxLength: LONGUEUR });
    const note = el('input', { value: b.remarque, maxLength: 300 });
    const voir = () => { alerte.textContent = probleme(b); compter(); };
    champ.oninput = () => { b.texte = champ.value; voir(); };
    note.oninput = () => { b.remarque = note.value; };
    zone.replaceChildren(el('label', {}, d.mien, champ), alerte, el('label', {}, d.remarque, note),
      el('button', { type: 'button', className: 'btn clair', textContent: d.annuler, onclick: () => fermer(true) }));
    voir();
    if (viser) champ.focus();
  };
  if (brouillons.has(id)) ouvrir(); else fermer();
  return li;
}

async function afficher() {
  const moi = ++demande;
  let t, en;
  try { [t, en] = await Promise.all([charger(langue), charger('en')]); }
  catch { if (moi === demande) { $('k-compte').textContent = d.panne; $('k-liste').replaceChildren(); $('k-plus').hidden = true; } return; }
  if (moi !== demande) return;                      // une autre langue a été choisie entre-temps
  // une correction ouverte puis laissée telle quelle n'est pas gardée
  for (const [k, b] of brouillons) if (b.texte.trim() === b.avant && !b.remarque) brouillons.delete(k);
  const q = simple($('k-cherche').value.trim());
  // le numéro est la place du texte dans le fichier, la même dans toutes les langues ; cherché, il passe en premier
  const cles = Object.keys(t), numeros = new Map(cles.map((k, i) => [k, i + 1]));
  const exact = cles[(q.match(/^(?:#|n°?)? *(\d+)$/) || [])[1] - 1];
  const trouves = cles.filter((k) => k === exact || !q || [source(k), t[k], en[k] || ''].some((x) => simple(x).includes(q)));
  if (exact) trouves.sort((a, b) => (b === exact) - (a === exact));
  $('k-compte').textContent = trouves.length ? dire(d.compte, trouves.length) : d.vide;
  $('k-liste').replaceChildren(...trouves.slice(0, montres).map((k) => ligne(k, t[k], en[k], numeros.get(k))));
  $('k-plus').hidden = trouves.length <= montres;
  compter();
}

$('k-langue').append(...Object.entries(LANGUES).map(([c, n]) => el('option', { value: c, textContent: n, selected: c === langue })));
$('k-langue').onchange = (e) => { langue = e.target.value; montres = PAR_PAGE; afficher(); };
let attente;
$('k-cherche').oninput = () => { clearTimeout(attente); attente = setTimeout(() => { montres = PAR_PAGE; afficher(); }, 200); };
$('k-cherche').onkeydown = (e) => { if (e.key === 'Enter') e.preventDefault(); };   // Entrée cherche, n'envoie pas
$('k-plus').onclick = async () => { const n = montres; montres += PAR_PAGE; await afficher(); $('k-liste').children[n]?.querySelector('button, textarea').focus(); };
addEventListener('beforeunload', (e) => { if (valables().length) e.preventDefault(); });

f.addEventListener('submit', async (e) => {
  e.preventDefault();
  const bouton = $('k-envoyer'), envoi = valables();
  if (bouton.disabled) return;
  bouton.disabled = true;
  let ok = false;
  try {
    ok = (await fetch('/contribution/envoyer', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({
      site_web: f.elements.site_web.value, propositions: envoi.map(({ l, cle, texte, remarque }) => ({ l, cle, texte: texte.trim(), remarque })) }) })).ok;
  } catch { /* pas de réseau */ }
  if (ok) { brouillons.clear(); await afficher(); }
  compter();
  location.replace(ok ? '#merci' : '#rate');
  $(ok ? 'merci' : 'rate').focus();
});
f.hidden = false;
afficher();
