"""Formulaire de contact et gestion du site : reçoit les messages, puis les envoie par e-mail ou les range dans /messages.

  python3 messages.py                 reçoit les messages (service « contact ») et ouvre la page privée
  python3 messages.py lire            affiche les messages rangés
  python3 messages.py effacer NUMÉRO  efface un message
"""
import json, os, re, secrets, smtplib, ssl, sys, threading, time
from email.message import EmailMessage
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

import traductions

DOSSIER = Path(os.environ.get("MESSAGES", "/messages"))
REGLAGES = Path(os.environ.get("REGLAGES", "/reglages"))
JOURS = max(1, int(os.environ.get("CONTACT_JOURS") or 180))
LANGUES = ("en", "fr", "de", "it", "es", "pt", "nl", "zh")
PAR_HEURE, MAXIMUM, TAILLE = 30, 1000, 40000      # tous visiteurs confondus : aucune adresse IP n'est regardée
recus, verrou = [], threading.Lock()
reglage = lambda n: os.environ.get(n, "").strip()


def ranges():
    return sorted(DOSSIER.glob("*.json"))


def nettoyer():
    for f in ranges():
        if time.time() - f.stat().st_mtime > JOURS * 86400:
            f.unlink(missing_ok=True)


def effacer(numero):
    f = DOSSIER / f"{numero}.json"
    if not re.fullmatch(r"[0-9]{8}-[0-9]{6}-[0-9a-f]{6}", numero) or not f.exists():
        return False
    f.unlink(missing_ok=True)
    return True


def envoyer(m):
    """Envoie le message au propriétaire du site ; faux si l'e-mail n'est pas réglé."""
    serveur, vers = reglage("SMTP_SERVEUR"), reglage("DESTINATAIRE")
    if not serveur or not vers:
        return False
    e = EmailMessage()
    e["Subject"] = "Message du site Chablais TV OS Light"
    e["From"], e["To"], e["Reply-To"] = reglage("SMTP_UTILISATEUR") or vers, vers, m["mail"]
    e.set_content(f"Nom : {m['nom'] or '-'}\nE-mail : {m['mail']}\nLangue : {m['langue']}\n\n{m['message']}\n")
    port, tls = int(reglage("SMTP_PORT") or 587), ssl.create_default_context()
    with (smtplib.SMTP_SSL(serveur, port, timeout=15, context=tls) if port == 465 else smtplib.SMTP(serveur, port, timeout=15)) as s:
        if port != 465:
            s.starttls(context=tls)
        if reglage("SMTP_UTILISATEUR"):
            s.login(reglage("SMTP_UTILISATEUR"), reglage("SMTP_MOTDEPASSE"))
        s.send_message(e)
    return True


def ranger(m):
    nom = time.strftime("%Y%m%d-%H%M%S-") + secrets.token_hex(3)
    provisoire = DOSSIER / f"{nom}.tmp"
    provisoire.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    provisoire.rename(DOSSIER / f"{nom}.json")


def lire_formulaire(corps):
    """Le message, None s'il n'est pas valable, ou False si un robot a rempli le champ caché."""
    d = {k: v[0].strip() for k, v in parse_qs(corps.decode("utf-8", "replace"), max_num_fields=10).items()}
    if d.get("site_web"):
        return False
    m = {"date": time.strftime("%Y-%m-%d %H:%M"), "langue": d.get("l", ""), "nom": " ".join(d.get("nom", "").split()),
         "mail": d.get("mail", ""), "message": d.get("message", "").replace("\r\n", "\n")}
    # ni espace ni caractère spécial dans l'adresse : elle sert dans l'en-tête de l'e-mail
    if len(m["nom"]) > 100 or len(m["mail"]) > 200 or not re.fullmatch(r"[^\s@<>,;:\"()\[\]\\]+@[^\s@<>,;:\"()\[\]\\]+\.[^\s@<>,;:\"()\[\]\\]+", m["mail"]):
        return None
    return m if 1 <= len(m["message"]) <= 5000 else None


def recevoir(corps):
    if (REGLAGES / "contact-ferme").exists():
        return False
    m = lire_formulaire(corps)
    if m is None:
        return False
    if m is False:
        return True                                 # le robot croit avoir réussi
    with verrou:
        recus[:] = [t for t in recus if time.time() - t < 3600]
        if len(recus) >= PAR_HEURE:
            return False
        recus.append(time.time())
    try:
        if envoyer(m):
            return True
    except Exception as e:                          # message gardé ici : rien n'est perdu si la messagerie refuse
        print("E-mail non envoyé, message gardé sur le serveur :", type(e).__name__, flush=True)
    try:
        nettoyer()
        if len(ranges()) >= MAXIMUM:
            return False
        ranger(m)
    except OSError as e:
        print("Message non enregistré :", type(e).__name__, flush=True)
        return False
    print("Nouveau message reçu.", flush=True)
    return True


class Contact(BaseHTTPRequestHandler):
    timeout = 20

    def do_POST(self):
        try:
            taille = int(self.headers.get("Content-Length", ""))
        except ValueError:
            taille = 0
        contribution = self.path == "/contribution/envoyer"
        if self.headers.get("Sec-Fetch-Site", "same-origin") != "same-origin" or not 0 < taille <= (traductions.TAILLE if contribution else TAILLE):
            return self.repondre(400)
        if contribution:                            # envoyé par contribution.js
            return self.repondre(204 if traductions.recevoir(self.rfile.read(taille)) else 422)
        corps = self.rfile.read(taille)
        ok = recevoir(corps)
        if self.headers.get("X-Formulaire"):        # envoyé par contact.js, qui affiche le résultat
            return self.repondre(204 if ok else 422)
        langue = parse_qs(corps.decode("utf-8", "replace")).get("l", [""])[0]
        self.repondre(303, f"/{langue if langue in LANGUES else 'en'}/contact/#{'envoye' if ok else 'erreur'}")

    def repondre(self, statut, vers=""):
        self.send_response(statut)
        if vers:
            self.send_header("Location", vers)
        if statut != 204:
            self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *a):
        pass


def chaque_jour():
    while True:
        try:
            nettoyer()
            traductions.nettoyer()
        except OSError:
            pass
        time.sleep(86400)


if __name__ == "__main__":
    if sys.argv[1:2] == ["lire"]:
        nettoyer()
        for f in ranges():
            m = json.loads(f.read_text(encoding="utf-8"))
            propre = lambda t: "".join(c for c in t if c == "\n" or c.isprintable())
            print(f"— {f.stem}\n{m['date']} · {propre(m['nom']) or 'sans nom'} · {propre(m['mail'])} · {propre(m['langue'])}\n\n{propre(m['message'])}\n")
        print(len(ranges()), "message(s)")
    elif sys.argv[1:2] == ["effacer"] and len(sys.argv) == 3:
        print("Effacé." if effacer(sys.argv[2]) else "Aucun message avec ce numéro.")
    elif len(sys.argv) > 1:
        print(__doc__)
    else:
        import lecture                              # la page privée, sur son propre port
        lecture.messages = sys.modules["__main__"]
        threading.Thread(target=chaque_jour, daemon=True).start()
        threading.Thread(target=ThreadingHTTPServer(("", 8071), lecture.Lecture).serve_forever, daemon=True).start()
        ThreadingHTTPServer(("", 8070), Contact).serve_forever()
