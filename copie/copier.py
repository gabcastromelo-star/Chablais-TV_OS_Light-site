"""Garde une copie du projet GitHub : fichiers, historique et image de la dernière version.

Tout est écrit dans /data : si GitHub ne répond pas, la dernière copie reste en ligne.
"""
import hashlib, html, io, json, os, re, shutil, subprocess, tarfile, time, traceback, urllib.request
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote, urlsplit

import markdown
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_for_filename
from pygments.util import ClassNotFound

DEPOT = os.environ.get("DEPOT", "gabcastromelo-star/Chablais-TV_OS_Light")
MINUTES = max(5, int(os.environ.get("MINUTES", "15")))
DATA = Path(os.environ.get("DATA", "/data"))
GIT, VERSIONS, FICHIERS, WWW = DATA / "depot.git", DATA / "versions", DATA / "fichiers", DATA / "www"
STATIC = Path(__file__).parent.parent / "site/static"
# change si ce programme, un style ou un script change : pages refaites, et le navigateur ne garde pas l'ancien style
MODELE = hashlib.sha256(b"".join(f.read_bytes() for f in [Path(__file__), *sorted(STATIC.glob("*.[cj]s*"))])).hexdigest()[:8]
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico"}
REGLAGES = Path(os.environ.get("REGLAGES", "/reglages"))      # partagé avec la gestion du site
PROBLEMES = []                                          # ce qui a raté pendant ce tour
NOTES = [[]]                                            # versions publiées, relues à chaque tour
FORMAT = HtmlFormatter(linenos="table", cssclass="src", anchorlinenos=True, lineanchors="L")


def git(*a, brut=False):
    r = subprocess.run(["git", "--git-dir", str(GIT), *a], check=True, capture_output=True, timeout=600)
    return r.stdout if brut else r.stdout.decode("utf-8", "replace")


def telecharger_depot():
    if not (GIT / "HEAD").exists():
        shutil.rmtree(GIT, ignore_errors=True)
        subprocess.run(["git", "clone", "-q", "--mirror", f"https://github.com/{DEPOT}.git", str(GIT)], check=True, timeout=900)
    else:
        git("fetch", "-q", "--prune", "origin")
    return git("rev-parse", "HEAD").strip()


def taille(n):
    for u in ("o", "Ko", "Mo"):
        if n < 1024:
            return f"{n:.0f} {u}"
        n /= 1024
    return f"{n:.1f} Go"


def url(genre, chemin=""):
    c = quote(str(chemin))
    return {"d": f"/code/d/{c}/" if c else "/code/", "f": f"/code/f/{c}.html", "raw": f"/code/raw/{c}"}[genre]


def page(titre, corps, chemin=""):
    fil = ['<a href="/code/">' + html.escape(DEPOT.split("/")[1]) + "</a>"]
    parts = PurePosixPath(chemin).parts if chemin else ()
    for i, p in enumerate(parts):
        fil.append(f"<b>{html.escape(p)}</b>" if i == len(parts) - 1 else f'<a href="{url("d", "/".join(parts[:i + 1]))}">{html.escape(p)}</a>')
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(titre)} · Chablais TV OS Light</title><link rel="icon" href="/static/logo.svg"><link rel="stylesheet" href="/static/site.css?v={MODELE}"><link rel="stylesheet" href="/static/code.css?v={MODELE}"><link rel="stylesheet" href="/style.css"><script src="/static/theme.js?v={MODELE}"></script><script src="/static/menu.js?v={MODELE}" defer></script><script src="/static/code.js?v={MODELE}" defer></script></head><body>
<header class="barre"><a class="marque" href="/"><img src="/static/logo.svg" alt="" width="34" height="34"><span>Chablais TV <b>OS</b> Light</span></a>
<nav id="menu"><a href="/code/" data-t="fichiers">Fichiers</a><a href="/code/historique.html" data-t="historique">Historique</a><a class="dl" href="/fr/download/" data-t="telecharger">Télécharger</a></nav>
<a class="github" href="https://github.com/{html.escape(DEPOT)}" title="GitHub"><img src="/static/github.svg" alt="GitHub" width="26" height="26"></a><button class="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="menu"><span></span></button></header>
<main class="code"><p class="fil">{" / ".join(fil)}</p>{corps}</main></body></html>"""


def rendre_md(texte, dossier, existants):
    # couleurs LaTeX de GitHub : on garde le mot en gras
    texte = re.sub(r"\$\\color\{[^}]*\}\{\\textsf\{\\textbf\{([^}]*)\}\}\}\$", r"**\1**", texte)
    # GitHub accepte une liste juste après une phrase ; ce convertisseur veut une ligne vide (hors blocs de code)
    morceaux = re.split(r"(^```.*?^```)", texte.replace("\r\n", "\n"), flags=re.M | re.S)
    morceaux[::2] = [re.sub(r"(?m)^(?![-*+>|#\s]|\d+\.)(.+)\n(?=(?:[-*+]|\d+\.) )", r"\1\n\n", m) for m in morceaux[::2]]
    texte = "".join(morceaux)
    ancre = lambda v, s: re.sub(r"[^\w\- ]", "", v.lower()).strip().replace(" ", s)
    h = markdown.markdown(texte, extensions=["tables", "fenced_code", "sane_lists", "toc", "md_in_html"], extension_configs={"toc": {"slugify": ancre}})

    def lien(m):
        attr, u = m[1], html.unescape(m[2])
        s = urlsplit(u)
        if s.scheme or u.startswith(("#", "//")):
            return m[0]
        cible = os.path.normpath(os.path.join(dossier, unquote(s.path))).replace("\\", "/")
        if cible not in existants:
            return m[0]
        genre = "raw" if attr == "src" or cible.endswith(".pdf") else existants[cible]
        return f'{attr}="{url(genre, cible)}{"#" + s.fragment if s.fragment else ""}"'
    h = re.sub(r'\b(href|src)="([^"]*)"', lien, h)
    # aucune image d'un autre site : l'adresse IP du visiteur n'est envoyée à personne
    h = re.sub(r" (?=[:;?!»](?:\s|<))|(?<=«) ", "\u00a0", h)        # ponctuation française jamais seule à la ligne
    return '<div class="md">' + re.sub(r'<img\b[^>]*src="(?:https?:)?//[^>]*>', "", h) + "</div>"


def historique(n=100):
    lignes = []
    # auteur et date seulement : l'adresse e-mail n'est jamais affichée
    for l in git("log", f"-{n}", "--no-merges", "--format=%h%x1f%ad%x1f%an%x1f%s", "--date=short").splitlines():
        h, d, a, s = l.split("\x1f")
        lignes.append(f'<tr><td class="nw">{d}</td><td>{html.escape(s)}</td><td class="nw">{html.escape(a)}</td><td><code>{h}</code></td></tr>')
    return "".join(lignes)


def zone(f):
    if f.startswith("docs/") or f.endswith(".md") or f == "LICENSE":
        return "docs"
    return {"shell": "tv", "remote": "remote", "server": "server", "build": "image"}.get(f.split("/")[0])


def activite(n=60):
    """Dernières modifications, avec la partie du projet touchée ; les doublons du même jour sont regroupés."""
    res = []
    for bloc in git("log", f"-{n}", "--no-merges", "--name-only", "--format=%x1e%ad%x1f%an%x1f%s", "--date=short").split("\x1e")[1:]:
        tete, *fichiers = bloc.strip().splitlines()
        d, a, s = tete.split("\x1f")
        z = sorted({x for f in fichiers if f and (x := zone(f))})
        if res and (res[-1]["date"], res[-1]["titre"], res[-1]["auteur"]) == (d, s, a):
            res[-1]["fois"] += 1
        else:
            res.append({"date": d, "auteur": a, "titre": s, "zones": z, "fois": 1})
    return res[:20]


def versions():
    """Notes de toutes les versions publiées, gardées sur le disque si GitHub ne répond pas."""
    garde = DATA / "versions.json"
    try:
        rels = api("releases?per_page=30")
        garde.write_text(json.dumps([{k: r[k] for k in ("tag_name", "body", "prerelease", "published_at")} for r in rels if not r["draft"]]), encoding="utf-8")
    except Exception as e:
        print("Notes de version non lues :", e, flush=True)
    return json.loads(garde.read_text(encoding="utf-8")) if garde.exists() else []


def construire(commit, version, notes):
    tmp = VERSIONS / ("." + commit)
    shutil.rmtree(tmp, ignore_errors=True)
    raw = tmp / "raw"
    raw.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", commit, brut=True))) as t:
        t.extractall(raw, filter="data")
    (tmp / "source.zip").write_bytes(git("archive", "--format=zip", "--prefix=Chablais-TV_OS_Light/", commit, brut=True))
    fichiers = sorted(p for p in raw.rglob("*") if p.is_file() and not p.is_symlink())
    existants = {p.relative_to(raw).as_posix(): "f" for p in fichiers}
    existants |= {p.relative_to(raw).as_posix(): "d" for p in raw.rglob("*") if p.is_dir()}

    def ecrire(chemin, contenu):
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_text(contenu, encoding="utf-8")

    for p in fichiers:
        r = p.relative_to(raw).as_posix()
        outils = f'<p class="outils"><span>{taille(p.stat().st_size)}</span><a href="{url("raw", r)}" data-t="brut">Fichier brut</a></p>'
        if p.suffix.lower() in IMAGES:
            vue = f'<p class="apercu"><img src="{url("raw", r)}" alt=""></p>'
        else:
            octets = p.read_bytes()
            if len(octets) > 400_000 or b"\0" in octets[:8000]:
                vue = '<p class="note" data-t="binaire">Ce fichier ne s\'affiche pas ici : ouvrez le fichier brut.</p>'
            else:
                texte = octets.decode("utf-8", "replace")
                if p.suffix == ".md":
                    vue = rendre_md(texte, os.path.dirname(r), existants)
                    # le document seul, pour l'espace Docs du site
                    ecrire(tmp / "doc" / (r + ".html"), re.sub(r"<h1.*?</h1>", "", vue, flags=re.S))
                else:
                    try:
                        lx = get_lexer_for_filename(p.name)
                    except ClassNotFound:
                        lx = TextLexer()
                    vue = '<div class="cadre">' + highlight(texte, lx, FORMAT) + "</div>"
        ecrire(tmp / "f" / (r + ".html"), page(r, outils + vue, r))

    ordre = lambda e: (e.is_file(), e.name.lower())
    for d in (p for p in raw.rglob("*") if p.is_dir()):
        r = d.relative_to(raw).as_posix()
        lignes = []
        for e in sorted(d.iterdir(), key=ordre):
            c = e.relative_to(raw).as_posix()
            dossier = e.is_dir()
            lignes.append(f'<tr><td class="{"dos" if dossier else "fic"}"><a href="{url("d" if dossier else "f", c)}">{html.escape(e.name)}</a></td><td class="nw">{"" if dossier else taille(e.stat().st_size)}</td></tr>')
        corps = f'<table class="liste">{"".join(lignes)}</table>'
        ecrire(tmp / "d" / r / "index.html", page(r, corps, r))
    if (raw / "docs/INSTALL.md").exists():
        notice = rendre_md((raw / "docs/INSTALL.md").read_text(encoding="utf-8"), "docs", existants)
        ecrire(tmp / "install.html", re.sub(r"<h1.*?</h1>", "", notice, flags=re.S))
    ecrire(tmp / "historique.html", page("Historique", f'<h1 data-t="historique">Historique</h1><div class="cadre"><table class="liste histo">{historique()}</table></div>'))
    derniere = next((r["tag_name"] for r in notes if not r["prerelease"]), None)
    ecrire(tmp / "versions.json", json.dumps({"commit": commit[:7], "date": git("log", "-1", "--format=%ad", "--date=short", commit).strip(),
        # la racine du projet : c'est la page « Versions et code » du site qui l'affiche
        "fichiers": [{"nom": e.name, "url": url("d" if e.is_dir() else "f", e.name), "taille": None if e.is_dir() else e.stat().st_size} for e in sorted(raw.iterdir(), key=ordre) if e.name in existants],
        "activite": activite(), "versions": [
        {"version": r["tag_name"].removeprefix("v"), "date": r["published_at"], "beta": r["prerelease"], "actuelle": r["tag_name"] == derniere,
         "notes": rendre_md(r["body"] or "", "", existants)} for r in notes]}))
    ecrire(tmp / "release.json", json.dumps(version or {}))
    return tmp


def api(chemin):
    q = urllib.request.Request(f"https://api.github.com/repos/{DEPOT}/{chemin}", headers={"User-Agent": "copie-chablais", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(q, timeout=30) as r:
        return json.load(r)


def derniere_version():
    rel = api("releases/latest")
    iso = next((a for a in rel["assets"] if re.fullmatch(r"[\w.+-]+\.iso", a["name"])), None)
    if not iso:
        return None
    return {"version": rel["tag_name"].removeprefix("v"), "nom": iso["name"], "taille": iso["size"], "iso": "", "source": iso["browser_download_url"], "date": rel["published_at"],
            "sha256": (iso.get("digest") or "").removeprefix("sha256:")}


def copier_iso(v):
    """Télécharge l'image, vérifie son empreinte, puis enlève l'ancienne. Renvoie l'adresse locale."""
    FICHIERS.mkdir(parents=True, exist_ok=True)
    cible = FICHIERS / v["nom"]
    marque = FICHIERS / (v["nom"] + ".sha256")
    if not (cible.exists() and marque.exists() and marque.read_text().split()[0] == v["sha256"]):
        if not v["sha256"]:
            raise RuntimeError("pas d'empreinte sur GitHub : image non copiée")
        if shutil.disk_usage(DATA).free < v["taille"] * 1.2:
            raise RuntimeError("pas assez de place pour l'image")
        print("Téléchargement de", v["nom"], flush=True)
        part, h = FICHIERS / ".partiel", hashlib.sha256()
        with urllib.request.urlopen(v["source"], timeout=60) as r, open(part, "wb") as f:
            while bloc := r.read(1 << 20):
                h.update(bloc)
                f.write(bloc)
        if h.hexdigest() != v["sha256"]:
            part.unlink()
            raise RuntimeError("empreinte différente : image refusée")
        part.replace(cible)
        marque.write_text(f'{v["sha256"]}  {v["nom"]}\n')
    return "/fichiers/" + quote(v["nom"])


def publier(commit, version):
    notes = NOTES[0]
    cle = hashlib.sha256(json.dumps([commit, version, notes, MODELE]).encode()).hexdigest()[:16]
    final = VERSIONS / cle
    if WWW.is_symlink() and os.readlink(WWW) == f"versions/{cle}" and final.exists():
        return
    shutil.rmtree(final, ignore_errors=True)
    construire(commit, version, notes).rename(final)
    lien = DATA / ".www"
    lien.unlink(missing_ok=True)
    lien.symlink_to(f"versions/{cle}")
    lien.replace(WWW)                                  # bascule d'un coup : jamais de page à moitié écrite
    for v in VERSIONS.iterdir():
        if v.name != cle:
            shutil.rmtree(v, ignore_errors=True)
    print("Copie à jour :", commit[:7], (version or {}).get("version", "sans version"), flush=True)


def tour(connue):
    commit = telecharger_depot()
    NOTES[0] = versions()
    try:
        v = derniere_version()
    except Exception as e:
        print("Version non lue :", e, flush=True)
        PROBLEMES.append(f"version non lue ({e})")
        v = None
    if v is None:
        publier(commit, connue)
        return connue
    # tant que la nouvelle image n'est pas arrivée et contrôlée, l'ancienne reste proposée ;
    # le bouton du site ne mène jamais à GitHub
    if not (connue and connue.get("sha256") == v["sha256"] and connue.get("iso")):
        publier(commit, connue if connue and connue.get("iso") else v)
    try:
        v["iso"] = copier_iso(v)
    except Exception as e:
        print("Image non copiée :", e, flush=True)
        PROBLEMES.append(f"image non copiée ({e})")
        return connue
    publier(commit, v)
    for f in FICHIERS.iterdir():
        if f.name not in (v["nom"], v["nom"] + ".sha256"):
            f.unlink()
    return v


def noter(**k):
    """État de la copie, lu par la gestion du site."""
    try:
        (REGLAGES / "copie.tmp").write_text(json.dumps(k), encoding="utf-8")
        (REGLAGES / "copie.tmp").replace(REGLAGES / "copie.json")
    except OSError:
        pass


def attendre():
    """Jusqu'au prochain tour, ou dès que la gestion du site le demande."""
    fin = time.time() + MINUTES * 60
    while time.time() < fin and not (REGLAGES / "verifier").exists():
        time.sleep(2)


def main():
    VERSIONS.mkdir(parents=True, exist_ok=True)
    try:
        connue = json.loads((WWW / "release.json").read_text()) or None
    except (OSError, ValueError):
        connue = None
    while True:
        (REGLAGES / "verifier").unlink(missing_ok=True)
        PROBLEMES.clear()
        noter(en_cours=True)
        try:
            connue = tour(connue)
        except Exception as e:
            traceback.print_exc()
            PROBLEMES.append(f"GitHub n'a pas pu être lu ({type(e).__name__})")
        noter(en_cours=False, fin=time.time(), problemes=PROBLEMES)
        attendre()


if __name__ == "__main__":
    main()
