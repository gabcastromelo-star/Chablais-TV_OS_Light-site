// Bouton clair/foncé.
// Chargé avant l'affichage : la page n'apparaît jamais dans la mauvaise couleur. Le choix reste dans le navigateur.
(() => {
  const racine = document.documentElement;
  const lire = () => { try { return localStorage.getItem('theme'); } catch { return null; } };
  // la barre du navigateur, sur téléphone, prend la couleur du fond
  const barre = () => document.querySelector('meta[name=theme-color]')?.setAttribute('content', racine.classList.contains('clair') ? '#f7f9f3' : '#0a1510');
  racine.classList.toggle('clair', lire() === 'clair'); barre();
  const NOMS = { fr: 'Thème clair ou foncé', en: 'Light or dark theme', de: 'Helles oder dunkles Design', it: 'Tema chiaro o scuro', nl: 'Licht of donker thema', es: 'Tema claro u oscuro', pt: 'Tema claro ou escuro', zh: '浅色或深色主题' };
  document.addEventListener('DOMContentLoaded', () => {
    const l = new URLSearchParams(location.search).get('l') || racine.lang.slice(0, 2);
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'theme'; b.title = NOMS[l] || NOMS.en; b.setAttribute('aria-label', b.title);
    b.innerHTML = '<svg class="soleil" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/></svg><svg class="lune" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.2A8.3 8.3 0 0 1 9.8 4 8.3 8.3 0 1 0 20 14.2z"/></svg>';
    b.addEventListener('click', () => {
      const clair = racine.classList.toggle('clair'); barre();
      try { localStorage.setItem('theme', clair ? 'clair' : 'fonce'); } catch { /* navigation privée : le choix vaut pour cette page */ }
    });
    // le bouton et le logo GitHub côte à côte, dans un même groupe
    const g = document.querySelector('.github'), paire = document.createElement('div');
    paire.className = 'paire'; g.before(paire); paire.append(b, g);
  });
})();
