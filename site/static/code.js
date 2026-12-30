// Libellés de la copie du code dans la langue du site, transmise par l'adresse (?l=de) : rien n'est enregistré.
const T = {
  en: ['Files', 'History', 'Download', 'Raw file', 'This file cannot be shown here: open the raw file.', 'Menu'],
  de: ['Dateien', 'Verlauf', 'Herunterladen', 'Rohdatei', 'Diese Datei wird hier nicht angezeigt: Öffnen Sie die Rohdatei.', 'Menü'],
  it: ['File', 'Cronologia', 'Scarica', 'File originale', 'Questo file non si può mostrare qui: apri il file originale.', 'Menu'],
  nl: ['Bestanden', 'Geschiedenis', 'Downloaden', 'Origineel bestand', 'Dit bestand kan hier niet worden getoond: open het originele bestand.', 'Menu'],
  es: ['Archivos', 'Historial', 'Descargar', 'Archivo original', 'Este archivo no se puede mostrar aquí: abre el archivo original.', 'Menú'],
  pt: ['Ficheiros', 'Histórico', 'Transferir', 'Ficheiro original', 'Este ficheiro não pode ser mostrado aqui: abra o ficheiro original.', 'Menu'],
  zh: ['文件', '历史记录', '下载', '原始文件', '此文件无法在此显示，请打开原始文件。', '菜单'],
};
const CLES = ['fichiers', 'historique', 'telecharger', 'brut', 'binaire'];
const demande = new URLSearchParams(location.search).get('l');
const l = demande === 'fr' || T[demande] ? demande : (navigator.languages || []).map((x) => x.slice(0, 2)).find((x) => x === 'fr' || T[x]) || 'en';
if (l === 'fr' || T[l]) {
  document.documentElement.lang = l === 'zh' ? 'zh-Hans' : l;
  if (T[l]) {
    // le contenu du projet (documents, titres de l'historique) reste en français
    document.querySelectorAll('main .md, .histo td:nth-child(2)').forEach((e) => { e.lang = 'fr'; });
    if (location.pathname.endsWith('/historique.html')) document.title = `${T[l][1]} · Chablais TV OS Light`;
    document.querySelector('.burger').setAttribute('aria-label', T[l][5]);
  }
  if (T[l]) document.querySelectorAll('[data-t]').forEach((e) => { e.textContent = T[l][CLES.indexOf(e.dataset.t)]; });
  if (T[l]) document.querySelectorAll('.nw, .outils span, .btn').forEach((e) => { e.textContent = e.textContent.replace(/(\d) ([KMG]?)o$/, '$1 $2B'); });
  document.querySelector('.marque').href = `/${l}/`;
  document.querySelector('.dl').href = `/${l}/download/`;
  document.querySelectorAll('a[href^="/code/"]').forEach((a) => {
    const u = new URL(a.href);
    if (/^\/code\/(raw\/|source\.zip)/.test(u.pathname)) return;
    u.searchParams.set('l', l);
    a.href = u.pathname + u.search + u.hash;
  });
}
