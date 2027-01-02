"""Page privée : messages du formulaire et gestion du site. Jamais reliée au site public."""
import hmac, html, json, os, secrets, shutil, threading, time, urllib.request
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

import messages, traductions

ICI, LOGO = Path(__file__).parent, Path(__file__).parent.parent / "site/static/logo.svg"
VERSION = (ICI.parent / "VERSION").read_text(encoding="utf-8").strip()
DUREE = 12 * 3600
DATA, REGLAGES = Path(os.environ.get("DATA", "/data")), Path(os.environ.get("REGLAGES", "/reglages"))
TV = os.environ.get("TV", "http://tv:8090")
sessions, essai = {}, threading.Lock()
motdepasse = lambda: os.environ.get("MESSAGES_MOTDEPASSE", "")
e = html.escape


def page(corps, titre="Messages", tete=""):
    # email_off : sinon Cloudflare remplace les adresses des messages par « [email protected] »
    return f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>{titre} – Chablais TV OS Light</title><link rel="icon" href="/logo.svg" type="image/svg+xml"><link rel="stylesheet" href="/style.css">{tete}</head><body><!--email_off-->{corps}<!--/email_off--><p class="version">Chablais TV OS Light · version du site : {e(VERSION)}</p></body></html>'''


def connexion(faux=False):
    if len(motdepasse()) < 10:
        return page('''<main class="entree"><img src="/logo.svg" alt="" width="64" height="64"><h1>Choisissez un mot de passe</h1>
<p>Dans le fichier <code>.env</code> du site, écrivez un mot de passe d'au moins 10 caractères après <code>MESSAGES_MOTDEPASSE=</code>, puis relancez le site.</p></main>''')
    return page(f'''<main class="entree"><img src="/logo.svg" alt="" width="64" height="64"><h1>Gestion du site</h1>
<form method="post" action="/entrer"><label for="m">Mot de passe</label><input id="m" name="m" type="password" autocomplete="current-password" required autofocus{' aria-describedby="faux"' if faux else ''}>
{'<p class="faux" id="faux" role="alert">Ce mot de passe est incorrect.</p>' if faux else ''}<button>Ouvrir</button></form></main>''')


def haut(ici):
    lien = lambda u, nom: f'<a href="{u}"{' aria-current="page"' if u == ici else ""}>{nom}</a>'
    return f'''<div class="haut"><img src="/logo.svg" alt="" width="42" height="42"><nav>{lien("/", "Messages")}{lien("/traductions", "Traductions")}{lien("/site", "Site")}</nav><a class="b" href="{ici}">Actualiser</a><form method="post" action="/sortir"><button class="b">Se déconnecter</button></form></div>'''


def lire_json(f):
    try:
        return json.loads(f.read_text(encoding="utf-8")) or {}
    except (OSError, ValueError):
        return {}


def mo(n):
    return f"{n / 1e9:.1f} Go".replace(".", ",") if n >= 1e9 else f"{n / 1e6:.0f} Mo"


def interrupteur(nom, titre, texte):
    ferme = (REGLAGES / f"{nom}-ferme").exists()
    return f'''<article><header><h2>{titre}</h2><p class="{"faux" if ferme else "ok"}">{"Fermée" if ferme else "Ouverte"}</p></header><p class="texte">{texte}</p>
<form method="post" action="/regler"><input type="hidden" name="page" value="{nom}"><input type="hidden" name="etat" value="{"ouvrir" if ferme else "fermer"}"><button{"" if ferme else ' class="non"'}>{"Ouvrir" if ferme else "Fermer"} la page</button></form></article>'''


def gestion():
    v, c = lire_json(DATA / "www/release.json"), lire_json(REGLAGES / "copie.json")
    encours = c.get("en_cours") or (REGLAGES / "verifier").exists()
    iso = DATA / "fichiers" / (v.get("nom") or "-")
    prete = bool(v.get("iso")) and iso.is_file()
    if encours:
        dit = "Vérification de GitHub en cours. Si une nouvelle image arrive, cela peut prendre plusieurs minutes."
    elif c.get("fin"):
        dit = f'Dernière vérification : {time.strftime("%d.%m.%Y à %H:%M", time.localtime(c["fin"]))}.'
    else:
        dit = "Pas encore de vérification."
    soucis = "".join(f'<p class="faux">Problème : {e(p)}</p>' for p in c.get("problemes") or [])
    try:
        with urllib.request.urlopen(TV + "/tv/etat", timeout=3) as r:
            d = json.load(r)
        demo = f'{d["places"] - d["libres"]} TV utilisée(s) sur {d["places"]}, {d["attendent"]} visiteur(s) dans la file.'
    except Exception:
        demo = "La TV de démonstration ne répond pas."
    ligne = lambda a, b: f"<dt>{a}</dt><dd>{b}</dd>"
    infos = (ligne("Version", e(v.get("version") or "aucune")) + ligne("Publiée le", e(".".join(reversed((v.get("date") or "")[:10].split("-"))) or "-"))
             + ligne("Image ISO", f'{e(v["nom"])}, {mo(iso.stat().st_size)}' if prete else "pas encore prête")
             + ligne("Empreinte SHA-256", f'<code>{e(v.get("sha256") or "-")}</code>') + ligne("Place libre sur le serveur", mo(shutil.disk_usage(DATA).free)))
    return page(f'''{haut("/site")}<main><article><header><h2>Copie de GitHub</h2><p class="{"ok" if prete and not soucis else "faux"}">{"Prête" if prete and not soucis else "À surveiller"}</p></header>
<dl>{infos}</dl><p class="note" role="status">{dit}</p>{soucis}<form method="post" action="/verifier"><button{" disabled" if encours else ""}>Vérifier GitHub maintenant</button></form></article>
{interrupteur("demo", "Page Démo", demo + " Fermer la page éteint aussi les TV en cours d'utilisation.")}
{interrupteur("contact", "Page Contact", "Fermée, elle n'accepte plus de messages. Ceux déjà reçus restent ici.")}
{interrupteur("contribution", "Page Contribution", "Fermée, elle n'accepte plus de propositions de traduction. Celles déjà reçues restent ici.")}</main>''', "Site", '<meta http-equiv="refresh" content="4">' if encours else "")


def liste():
    messages.nettoyer()
    cartes = []
    for f in reversed(messages.ranges()):
        try:
            m = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):               # effacé entre-temps
            continue
        nom = e(m["nom"]) or "Sans nom"
        quand = f'{m["date"][8:10]}.{m["date"][5:7]}.{m["date"][:4]} à {m["date"][11:]}'
        cartes.append(f'''<article><header><h2>{nom}</h2><p>{e(quand)} · langue : {e(m["langue"])}</p></header>
<p class="mail">{e(m["mail"])}</p><div class="texte">{e(m["message"])}</div>
<footer><a class="b" href="mailto:{quote(m["mail"], safe="@")}?subject={quote("Votre message à Chablais TV OS Light")}">Répondre</a>
<details><summary>Effacer</summary><form method="post" action="/effacer"><input type="hidden" name="n" value="{e(f.stem)}"><button class="non">Oui, effacer ce message</button></form></details></footer></article>''')
    n = len(cartes)
    return page(f'''{haut("/")}
<main><p class="note">{"Aucun message pour l'instant." if not n else "1 message." if n == 1 else f"{n} messages."} Ils sont effacés après {messages.JOURS} jours.</p>{"".join(cartes)}</main>''')


def propositions():
    traductions.nettoyer()
    tout, cartes = traductions.toutes(), []
    ligne = lambda a, b: f"<dt>{a}</dt><dd>{e(b)}</dd>"
    for _, p in tout[-100:][::-1]:
        cartes.append(f'''<article><header><h2>{traductions.NOMS[p["langue"]]} · #{p["numero"]}</h2><p>{e(p["date"][8:10])}.{e(p["date"][5:7])}.{e(p["date"][:4])}</p></header>
<dl class="avis">{ligne("Français", traductions.source(p["cle"]))}{ligne("Aujourd'hui", p["avant"]) if p["langue"] != "fr" else ""}{ligne("Proposition", p["texte"])}{ligne("Remarque", p["remarque"]) if p["remarque"] else ""}</dl></article>''')
    n = len(tout)
    suite = " Les 100 plus récentes sont affichées, le rapport les contient toutes." if n > 100 else ""
    rapport = f'''<article><header><h2>Rapport</h2></header><p class="texte">Un fichier texte avec toutes les propositions. Une fois le fichier utilisé, effacez-les d'ici.</p>
<footer><a class="b" href="/rapport" download="rapport-traductions.txt">Télécharger le rapport</a><details><summary>Effacer</summary><form method="post" action="/effacer-traductions"><input type="hidden" name="n" value="{e(tout[-1][0].stem)}"><button class="non">Oui, tout effacer</button></form></details></footer></article>''' if tout else ""
    return page(f'''{haut("/traductions")}
<main><p class="note">{"Aucune proposition." if not n else "1 proposition." if n == 1 else f"{n} propositions."}{suite} Chacune est effacée après {traductions.JOURS} jours.</p>{rapport}{"".join(cartes)}</main>''', "Traductions")


class Lecture(BaseHTTPRequestHandler):
    timeout = 20

    def ouverte(self):
        try:
            jeton = SimpleCookie(self.headers.get("Cookie", "")).get("lecture")
        except CookieError:
            return ""
        jeton = jeton.value if jeton else ""
        return jeton if motdepasse() and sessions.get(jeton, 0) > time.time() else ""

    def do_GET(self):
        if self.path in ("/style.css", "/logo.svg"):
            f, genre = (ICI / "lecture.css", "text/css") if self.path == "/style.css" else (LOGO, "image/svg+xml")
            return self.rendre(200, f.read_bytes(), genre + "; charset=utf-8")
        if self.path == "/rapport" and self.ouverte():
            return self.rendre(200, traductions.rapport(), "text/plain; charset=utf-8")
        pages = {"/": liste, "/traductions": propositions, "/site": gestion}
        if self.path not in pages:
            return self.vers("/")
        self.rendre(200, (pages[self.path]() if self.ouverte() else connexion()).encode())

    def do_POST(self):
        origine = self.headers.get("Origin")
        try:
            taille = int(self.headers.get("Content-Length", ""))
        except ValueError:
            taille = -1
        if not 0 <= taille <= 4000 or (origine and urlsplit(origine).netloc != self.headers.get("Host")):
            return self.rendre(403, page("<main><h1>Demande refusée</h1></main>").encode())
        d = parse_qs(self.rfile.read(taille).decode("utf-8", "replace"))
        champ = lambda n: d.get(n, [""])[0]
        if self.path == "/entrer":
            with essai:                             # un seul essai à la fois, une seconde après chaque erreur
                bon = len(motdepasse()) >= 10 and hmac.compare_digest(champ("m").encode(), motdepasse().encode())
                if not bon:
                    time.sleep(1)
            if not bon:
                return self.rendre(401, connexion(True).encode())
            for j in [j for j, fin in list(sessions.items()) if fin < time.time()]:
                sessions.pop(j, None)
            jeton = secrets.token_urlsafe(32)
            sessions[jeton] = time.time() + DUREE
            sur = "; Secure" if self.headers.get("X-Forwarded-Proto") == "https" else ""
            return self.vers("/", f"lecture={jeton}; Path=/; HttpOnly; SameSite=Strict; Max-Age={DUREE}{sur}")
        jeton = self.ouverte()
        if jeton and self.path == "/sortir":
            sessions.pop(jeton, None)
            return self.vers("/", "lecture=; Path=/; Max-Age=0")
        if jeton and self.path == "/effacer":
            messages.effacer(champ("n"))
        if jeton and self.path == "/effacer-traductions":
            traductions.effacer(champ("n"))
            return self.vers("/traductions")
        if jeton and self.path == "/verifier":
            (REGLAGES / "verifier").touch()
            return self.vers("/site")
        if jeton and self.path == "/regler" and champ("page") in ("demo", "contact", "contribution"):
            marque = REGLAGES / f'{champ("page")}-ferme'
            marque.touch() if champ("etat") == "fermer" else marque.unlink(missing_ok=True)
            return self.vers("/site")
        self.vers("/")

    def vers(self, ou, cookie=""):
        self.rendre(303, b"", plus=[("Location", ou)] + ([("Set-Cookie", cookie)] if cookie else []))

    def rendre(self, statut, corps, genre="text/html; charset=utf-8", plus=()):
        self.send_response(statut)
        for k, x in (("Content-Type", genre), ("Content-Length", str(len(corps))), ("Cache-Control", "no-store"),
                     ("Content-Security-Policy", "default-src 'none'; style-src 'self'; img-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"),
                     ("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "same-origin"), *plus):
            self.send_header(k, x)
        self.end_headers()
        self.wfile.write(corps)

    def log_message(self, *a):
        pass
