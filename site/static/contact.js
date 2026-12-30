// Envoie le formulaire sans quitter la page : en cas d'échec, le texte écrit n'est pas perdu.
const f = document.querySelector('form.contact'), bouton = f.querySelector('button');
f.addEventListener('submit', async e => {
  e.preventDefault();
  bouton.disabled = true;
  let ok = false;
  try {
    ok = (await fetch(f.action, { method: 'POST', body: new URLSearchParams(new FormData(f)), headers: { 'X-Formulaire': '1' } })).ok;
  } catch { /* pas de réseau */ }
  if (ok) f.reset();
  bouton.disabled = false;
  location.replace(ok ? '#envoye' : '#erreur');
  document.getElementById(ok ? 'envoye' : 'erreur').focus();
});
