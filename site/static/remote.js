// Page Télécommande : la petite télécommande dessinée change avec les choix.
const tel = document.querySelector('.dessin');
const choisir = (b) => [...b.parentElement.children].forEach((x) => { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); });
for (const quoi of ['couleur', 'theme', 'nav']) {
  document.querySelectorAll(`.perso [data-${quoi}]`).forEach((b) => b.addEventListener('click', () => { choisir(b); tel.dataset[quoi] = b.dataset[quoi]; }));
}
document.querySelectorAll('[data-montre]').forEach((b) => b.addEventListener('click', () => {
  const on = b.classList.toggle('on');
  b.setAttribute('aria-pressed', on);
  tel.querySelector(`[data-app="${b.dataset.montre}"],[data-bloc="${b.dataset.montre}"]`).hidden = !on;
}));
