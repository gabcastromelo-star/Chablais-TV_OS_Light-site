// Notes de version et dernières modifications, préparées par la copie de GitHub.
const el = (n, c, t) => { const e = document.createElement(n); if (c) e.className = c; if (t) e.textContent = t; return e; };
const jour = (d) => new Date(d).toLocaleDateString(document.documentElement.lang, { day: 'numeric', month: 'long', year: 'numeric' });
const page = document.documentElement.lang.slice(0, 2);
// titres écrits par GitHub lui-même : traduits par motif, les futurs aussi
const F = '(.+\\.\\w+|LICENSE)';
const MOTIFS = [`^Update ${F}$`, `^Delete ${F}$`, `^Create ${F}$`, `^Rename ${F} to ${F}$`, '^Add files via upload$'].map((m) => new RegExp(m));
const AUTO = {
  en: ['Update $1', 'Delete $1', 'Create $1', 'Rename $1 to $2', 'Add files via upload'],
  fr: ['Mise à jour de $1', 'Suppression de $1', 'Création de $1', '$1 renommé en $2', 'Ajout de fichiers'],
  de: ['$1 aktualisiert', '$1 gelöscht', '$1 erstellt', '$1 in $2 umbenannt', 'Dateien hochgeladen'],
  it: ['Aggiornamento di $1', 'Eliminazione di $1', 'Creazione di $1', '$1 rinominato in $2', 'Caricamento di file'],
  es: ['Actualización de $1', 'Eliminación de $1', 'Creación de $1', '$1 renombrado como $2', 'Subida de archivos'],
  pt: ['Atualização de $1', 'Eliminação de $1', 'Criação de $1', 'Nome de $1 alterado para $2', 'Envio de ficheiros'],
  nl: ['$1 bijgewerkt', '$1 verwijderd', '$1 aangemaakt', '$1 hernoemd naar $2', 'Bestanden geüpload'],
  zh: ['更新 $1', '删除 $1', '创建 $1', '将 $1 重命名为 $2', '上传文件'],
};
const lireJson = (u) => fetch(u).then((r) => (r.ok ? r.json() : null)).catch(() => null);
Promise.all([lireJson('/code/versions.json'), lireJson(`/${page}/notes.json`)]).then(([d, tr]) => {
  if (!d) return;
  // sans traduction, le texte reste tel quel et il est signalé comme français
  const titre = (t) => {
    const i = MOTIFS.findIndex((m) => m.test(t));
    const x = tr?.activite[t] ?? (i < 0 ? null : t.replace(MOTIFS[i], AUTO[page][i]));
    const s = el('span', '', x ?? t);
    if (x === null && page !== 'fr') s.lang = 'fr';
    return s;
  };
  const v = document.querySelector('#versions');
  if (d.versions.length) v.replaceChildren(...d.versions.map((r, i) => {
    const a = el('article');
    const t = el('div');
    t.append(el('h2', '', r.version), el('p', 'note', jour(r.date)));
    if (r.actuelle || r.beta) t.append(el('p', 'etat', r.actuelle ? v.dataset.actuelle : v.dataset.beta));
    if (r.actuelle) { const b = el('a', 'btn', v.dataset.telecharger); b.href = `/${document.documentElement.lang.slice(0, 2)}/download/`; t.append(b); }
    const n = el('div', 'md'), x = tr?.versions[r.version];
    n.innerHTML = x ?? r.notes;
    if (!x && page !== 'fr') n.lang = 'fr';
    if (tr?.images?.includes(r.version)) {
      const g = el('img', 'vers-img');
      Object.assign(g, { src: `/static/img/version-${r.version}.webp`, alt: '', width: 2000, height: 900 });
      a.append(g);
    }
    a.append(t, n);
    return a;
  }));
  const act = document.querySelector('.activite');
  let date = '', liste;
  act.replaceChildren(...d.activite.flatMap((c) => {
    const li = el('li');
    const s = titre(c.titre);
    if (c.fois > 1) s.append(` (×${c.fois})`);
    li.append(s, el('small', '', [...c.zones.map((z) => act.dataset[z]), `${act.dataset.par} ${c.auteur}`].join(' · ')));
    if (c.date === date) { liste.append(li); return []; }
    date = c.date; liste = el('ul'); liste.append(li);
    return [el('h3', '', jour(c.date)), liste];
  }));
  // la remarque ne sert que s'il reste du français à l'écran
  document.querySelector('[data-notes]').hidden = !document.querySelector('#versions [lang=fr], .activite [lang=fr]');
  if (d.fichiers) {
    const lg = document.documentElement.lang.slice(0, 2);
    const u = lg === 'fr' ? 'o' : 'B';
    const poids = (n) => (n < 1024 ? `${n} ${u}` : n < 1048576 ? `${Math.round(n / 1024)} K${u}` : `${(n / 1048576).toFixed(1)} M${u}`);
    const t = el('table', 'liste');
    t.append(...d.fichiers.map((f) => {
      const tr = el('tr'), td = el('td', f.taille === null ? 'dos' : 'fic'), a = el('a', '', f.nom);
      a.href = `${f.url}?l=${lg}`;
      td.append(a);
      tr.append(td, el('td', 'nw', f.taille === null ? '' : poids(f.taille)));
      return tr;
    }));
    const code = document.querySelector('#code');
    code.querySelector('.fichiers').replaceChildren(t, el('p', 'note', `${code.dataset.copie} ${jour(d.date)} · ${d.commit}`));
  }
  // la page s'est allongée : on revient à la partie demandée
  if (location.hash.length > 1) document.getElementById(location.hash.slice(1))?.scrollIntoView();
}).catch(() => {});
