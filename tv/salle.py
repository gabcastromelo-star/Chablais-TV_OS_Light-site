"""Salle d'essai : quelques TV virtuelles, une par visiteur, et une file d'attente.

Chaque TV est le vrai programme de Chablais TV OS Light (pris dans la copie de GitHub, dernière version publiée), avec sa
propre mémoire, effacée à la fin. Rien n'est enregistré sur les visiteurs."""
import asyncio, hashlib, io, json, os, re, secrets, shutil, signal, subprocess, sys, tarfile, threading, time
from pathlib import Path
from urllib.parse import quote, urlsplit

from aiohttp import ClientError, ClientSession, ClientTimeout, WSMsgType, web

PLACES = max(1, int(os.environ.get("TV_PLACES") or 2))
DUREE = 60 * max(1, int(os.environ.get("TV_MINUTES") or 10))
INACTIF = 60 * float(os.environ.get("TV_INACTIF") or 2)
PARTI = 8                         # secondes sans aucun écran ouvert : onglet planté ou téléphone verrouillé
FILE_MAX = max(1, int(os.environ.get("TV_FILE") or 20))
ABSENT = 75                       # un onglet caché ne donne signe de vie qu'une fois par minute
DEPOT = Path(os.environ.get("DATA", "/data")) / "depot.git"
TMP = Path("/tmp/tv")
FERMEE = Path(os.environ.get("REGLAGES", "/reglages")) / "demo-ferme"      # posé par la gestion du site
ICI = Path(__file__).parent
COOKIE = "tv"
MSG = "Désactivé dans cette démo, c'est normal : cela marche sur une vraie installation"
# RTS et 20 Minutes : leurs contenus ne sont pas repris dans une démo publique
COUPES = {"rts": "Play RTS", "news": "20 Minutes"}
ACCUEIL = [{"id": i, "show": False, "place": p} for i, p in (("rts", "top"), ("rtp", "top"), ("news20", "bottom"))]
POSTS = {"shell/ready", "config", "config/reset", "system/volume", "system/audio", "cast/link", "cast/stop",
         "cast/layout", "yt/consent", "yt/history", "yt/subscribe"}
REGLAGES_FIXES = ("iptv_playlist", "remote_pin", "remote_lock", "browser_warm", "airplay")
# YouTube : son lecteur officiel est une page de youtube-nocookie.com placée dans la TV
CSP_TV = ("default-src 'none'; script-src 'self' https://www.youtube.com; frame-src https://www.youtube-nocookie.com; style-src 'self' 'unsafe-inline'; img-src * data: blob:; "
          "media-src * data: blob:; font-src 'self' data:; connect-src *; worker-src 'self' blob:; manifest-src 'self'; "
          "base-uri 'none'; form-action 'none'; frame-ancestors 'self'")


class Visiteur:
    def __init__(self):
        self.id, self.tel = secrets.token_urlsafe(24), secrets.token_urlsafe(9)
        self.vu = self.action = self.ecran_vu = time.monotonic()
        self.debut = self.proc = self.port = None
        self.pret = False
        self.ecrans = set()       # les fenêtres ouvertes sur cette TV
        self.vus = set()          # adresses proposées par la TV : les seules que le visiteur peut lui faire lire

    @property
    def reste(self):
        return max(0, int(self.debut + DUREE - time.monotonic())) if self.debut else DUREE


file, actifs = [], []             # visiteurs qui attendent ; visiteurs devant une TV
preparation = threading.Lock()


# ------------------------------------------------------------------ le programme de la TV
def git(*a):
    return subprocess.run(["git", "-c", "safe.directory=*", "--git-dir", str(DEPOT), *a], check=True, capture_output=True, timeout=60).stdout


def programme():
    """Dossier du programme, dans la dernière version publiée. Refait seulement si elle a changé."""
    try:
        ref = git("describe", "--tags", "--abbrev=0", "HEAD").decode().strip()
    except subprocess.CalledProcessError:
        ref = "HEAD"
    # version d'essai fournie avec le site : elle remplace celle qui est publiée, jusqu'à la version suivante
    essai = ICI / f"essai-{ref}.tar.gz"
    archive = essai.read_bytes() if essai.exists() else None
    ident = hashlib.sha256(archive).hexdigest()[:12] if archive else git("rev-parse", ref + "^{commit}").decode().strip()[:12]
    cible = TMP / f"programme-{ident}"
    if not cible.exists():
        neuf = TMP / f"neuf-{ident}"
        shutil.rmtree(neuf, ignore_errors=True)
        with tarfile.open(fileobj=io.BytesIO(archive or git("archive", ref, "server", "shell", "remote"))) as t:
            t.extractall(neuf, filter="data")
        # photos et musiques d'exemple, dessinées une fois puis recopiées pour chaque TV
        subprocess.run([sys.executable, "-c", "import sys;from pathlib import Path;sys.path.insert(0,sys.argv[1]);from chablais import devdata;devdata.ensure(Path(sys.argv[2]))",
                        str(neuf / "server"), str(neuf / "exemples")], check=True, timeout=120)
        neuf.rename(cible)
        utilises = {getattr(v, "dossier", None) for v in actifs}
        for vieux in TMP.glob("programme-*"):
            if vieux != cible and vieux not in utilises:
                shutil.rmtree(vieux, ignore_errors=True)
    return cible


def programme_pret():
    with preparation:                                     # deux visiteurs en même temps : préparé une seule fois
        return programme()


async def allumer(app, v):
    memoire = TMP / f"memoire-{v.port}"
    try:
        v.dossier = await asyncio.to_thread(programme_pret)
        shutil.rmtree(memoire, ignore_errors=True)
        memoire.mkdir(parents=True)
        shutil.copytree(v.dossier / "exemples", memoire / "media")
        (memoire / "settings.json").write_text(json.dumps({"apple_remote_nav": False, "airplay": False, "browser_warm": False, "home_widgets": ACCUEIL}))
        v.proc = await asyncio.create_subprocess_exec(
            sys.executable, str(ICI / "lancer.py"), str(v.port), start_new_session=True,
            stdout=subprocess.DEVNULL, stderr=None if os.environ.get("TV_JOURNAL") else subprocess.DEVNULL,
            env={"PATH": os.environ["PATH"], "HOME": str(memoire), "TMPDIR": str(memoire), "LANG": "C.UTF-8", "TV": str(v.dossier),
                 "CHABLAIS_DATA": str(memoire), "PYTHONDONTWRITEBYTECODE": "1", "SORTIE": os.environ.get("SORTIE", "")})
        for _ in range(150):
            if v.proc.returncode is not None:
                raise RuntimeError("le programme s'est arrêté")
            try:
                async with app["http"].get(f"http://127.0.0.1:{v.port}/api/shell/ready", timeout=ClientTimeout(total=2)):
                    break
            except (ClientError, asyncio.TimeoutError):
                await asyncio.sleep(0.2)
        else:
            raise RuntimeError("le programme ne répond pas")
        v.debut = v.action = time.monotonic()
        v.ecran_vu, v.pret = v.debut + 12, True           # le temps que la page ouvre l'écran
    except Exception as e:                                # la place est rendue, la page propose de réessayer
        print("TV non démarrée :", type(e).__name__, e)
        await eteindre(v)


async def eteindre(v):
    if v in file:
        file.remove(v)
    if v not in actifs or getattr(v, "fini", False):
        return
    v.fini, v.pret = True, False
    for ws in list(v.ecrans):
        await ws.close()
    if v.proc and v.proc.returncode is None:
        try:
            os.killpg(v.proc.pid, signal.SIGTERM)
            await asyncio.wait_for(v.proc.wait(), 4)
        except asyncio.TimeoutError:
            pass
        except ProcessLookupError:
            pass
        try:
            os.killpg(v.proc.pid, signal.SIGKILL)         # aussi les programmes que la TV a lancés
        except ProcessLookupError:
            pass
        await v.proc.wait()
    await asyncio.to_thread(shutil.rmtree, TMP / f"memoire-{v.port}", True)
    actifs.remove(v)                                      # la place n'est libre qu'une fois tout effacé


async def surveiller(app):
    while True:
        t = time.monotonic()
        if FERMEE.exists():
            app["taches"].extend(asyncio.create_task(eteindre(v)) for v in file + actifs if not getattr(v, "fini", False))
        for v in [v for v in file if t - v.vu > ABSENT]:
            file.remove(v)
        for v in list(actifs):
            if any(e.role == "shell" for e in v.ecrans):
                v.ecran_vu = max(v.ecran_vu, t)
            if v.debut and (t - v.vu > ABSENT or t - v.ecran_vu > PARTI or t - v.action > INACTIF or not v.reste or v.proc.returncode is not None):
                app["taches"].append(asyncio.create_task(eteindre(v)))
        placer(app)
        app["taches"][:] = [x for x in app["taches"] if not x.done()]
        await asyncio.sleep(1)


def placer(app):
    while file and len(actifs) < PLACES:
        v = file.pop(0)
        v.port = next(p for p in range(9001, 9001 + PLACES) if p not in {a.port for a in actifs})
        actifs.append(v)
        app["taches"].append(asyncio.create_task(allumer(app, v)))


async def preparer():
    """Prêt avant le premier visiteur, puis à chaque nouvelle version."""
    while True:
        try:
            await asyncio.to_thread(programme_pret)
            await asyncio.sleep(900)
        except Exception:                                 # première mise en route : la copie de GitHub arrive
            await asyncio.sleep(10)


# ------------------------------------------------------------------ la page Démo
def qui(req):
    c = req.cookies.get(COOKIE, "")
    return next((v for v in actifs + file if c and c in (v.id, v.tel) and not getattr(v, "fini", False)), None)


def json_(d, **k):
    return web.json_response(d, headers={"Cache-Control": "no-store"}, **k)


def etat(v):
    libres = PLACES - len(actifs) - len(file)
    d = {"places": PLACES, "libres": max(0, libres), "attendent": len(file), "minutes": DUREE // 60, "etat": "libre"}
    if v in actifs:
        d |= {"etat": "tv" if v.pret else "demarrage", "reste": v.reste}
    elif v in file:
        r = file.index(v)
        fins = sorted(a.reste for a in actifs) or [0]
        d |= {"etat": "file", "rang": r + 1, "attente": fins[r % len(fins)] + DUREE * (r // PLACES)}
    return d


def meme_site(req):
    """Une page d'un autre site ne peut rien demander à la place du visiteur."""
    o = req.headers.get("Origin")
    return o is None or urlsplit(o).netloc.lower() == (req.host or "").lower()


async def api_etat(req):
    v = qui(req)
    if v:
        v.vu = time.monotonic()
        if "actif" in req.query:
            v.action = v.vu
    return json_(etat(v))


async def entrer(req):
    if not meme_site(req):
        raise web.HTTPForbidden()
    v = qui(req)
    if v:
        return json_(etat(v))
    if FERMEE.exists():
        return json_({"etat": "panne"})
    if len(file) >= FILE_MAX:
        return json_({**etat(None), "etat": "plein"})
    v = Visiteur()
    file.append(v)
    placer(req.app)
    r = json_(etat(v))
    r.set_cookie(COOKIE, v.id, httponly=True, samesite="Strict", path="/", secure=protocole(req) == "https")
    return r


async def quitter(req):
    if not meme_site(req):
        raise web.HTTPForbidden()
    v = qui(req)
    if v:
        req.app["taches"].append(asyncio.create_task(eteindre(v)))
    r = json_({"ok": True})
    r.del_cookie(COOKIE, path="/")
    return r


def protocole(req):
    return "https" if req.headers.get("X-Forwarded-Proto", "") == "https" else "http"


async def telephone(req):
    """Adresse du QR code affiché sur la TV : ce téléphone devient sa télécommande."""
    v = next((v for v in actifs if v.pret and secrets.compare_digest(v.tel, req.match_info["code"])), None)
    r = web.HTTPFound("/remote/" if v else "/")
    if v:
        r.set_cookie(COOKIE, v.tel, httponly=True, samesite="Lax", path="/", secure=protocole(req) == "https")
    raise r


# ------------------------------------------------------------------ vers la TV du visiteur
def refus():
    return web.json_response({"error": MSG, "message": MSG, "ok": False}, status=403, headers={"X-Demo": "1"})


async def relais(req):
    v = qui(req)
    if not v or not v.pret:
        raise web.HTTPForbidden(text="Aucune TV allumée") if req.path != "/ecran" else web.HTTPFound("/")
    chemin, http = req.path, req.app["http"]
    if ".." in chemin or not meme_site(req):
        raise web.HTTPForbidden()
    if chemin == "/ws":
        return await direct(req, v)
    if chemin == "/ecran":
        page = (v.dossier / "shell/index.html").read_text("utf-8").replace('<script type="module"', '<script src="/tv/ecran.js"></script>\n  <script type="module"', 1)
        return web.Response(text=page, content_type="text/html", headers={"Content-Security-Policy": CSP_TV, "Cache-Control": "no-store"})
    api, requete, corps = chemin.removeprefix("/api/") if chemin.startswith("/api/") else None, req.rel_url, None
    coupe = api and COUPES.get(api.split("/")[0])
    if api in ("browser/search", "browser/read", "browser/prepare"):
        coupe = "le navigateur"           # ce serveur ne va lire aucune page web pour un visiteur
    if coupe:
        return web.json_response({"error": f"C'est normal : {coupe} est désactivé dans cette démo. Il marche sur une vraie installation."}, status=403)
    if req.method == "POST":
        corps = await req.read()
        try:
            d = json.loads(corps or b"{}")
        except ValueError:
            raise web.HTTPBadRequest()
        if api == "system/power" and d.get("action") == "poweroff":
            req.app["taches"].append(asyncio.create_task(eteindre(v)))
            return web.json_response({"ok": True})
        if api not in POSTS or not isinstance(d, dict):
            return refus()
        if api == "config":
            corps = json.dumps({k: x for k, x in d.items() if k not in REGLAGES_FIXES}).encode()
    elif req.method not in ("GET", "HEAD"):
        raise web.HTTPMethodNotAllowed(req.method, ["GET", "POST"])
    if api == "pair/url":
        vue = re.sub(r"[^a-z]", "", req.query.get("view", ""))
        return web.json_response({"url": lien_tel(req, v) + (f"#{vue}" if vue else "")})
    if api == "qr.svg":
        d = req.query.get("data", "")
        requete = requete.with_query(data=d if d.startswith(lien_tel(req, v)) else lien_tel(req, v))
    # lire un podcast : seulement une adresse que la TV vient de proposer, jamais une adresse au choix
    if api == "podcasts/feed":
        q = req.query
        choisi = list(q) == ["id"] and re.fullmatch(r"\d{1,15}", q["id"])     # numéro d'un podcast « populaire »
        if not choisi and not (list(q) == ["url"] and q["url"] in v.vus):
            return refus()
    if api and api.startswith("yt/") and not re.fullmatch(r"(https://(www\.)?youtube\.com/channel/)?[\w@.\-]{0,64}/?", req.query.get("id", "")):
        raise web.HTTPBadRequest()
    entetes = {k: req.headers[k] for k in ("Range", "Content-Type", "If-Modified-Since", "If-None-Match") if k in req.headers}
    try:
        async with http.request(req.method, f"http://127.0.0.1:{v.port}{requete.raw_path_qs}", data=corps, headers=entetes, allow_redirects=False) as r:
            h = {k: x for k, x in r.headers.items() if k in ("Content-Type", "Content-Length", "Content-Range", "Accept-Ranges", "Last-Modified", "ETag", "Cache-Control")}
            h["Cache-Control"] = "private, " + h.get("Cache-Control", "no-cache")
            # une page venue d'ailleurs ne peut pas s'exécuter au nom du site
            h["Content-Security-Policy"] = "default-src 'none'; sandbox" if api else CSP_TV
            if api and "json" in h.get("Content-Type", ""):
                t = re.sub(rb"http://[\d.]+:%d/remote" % v.port, lien_tel(req, v).encode(), await r.read())
                # pas les réglages ni l'historique : le visiteur y écrit ce qu'il veut
                if api in ("podcasts/top", "podcasts/search") and len(v.vus) < 20000:
                    v.vus |= {json.loads(f'"{u}"') for u in re.findall(r'"(https?://[^"\s]+)"', t.decode("utf-8", "replace"))}
                h.pop("Content-Length", None)
                return web.Response(body=t, status=r.status, headers=h)
            rep = web.StreamResponse(status=r.status, headers=h)
            await rep.prepare(req)
            if req.method != "HEAD":
                async for bout in r.content.iter_chunked(65536):
                    await rep.write(bout)
            await rep.write_eof()
            return rep
    except (ConnectionResetError, ClientError, asyncio.TimeoutError):
        raise web.HTTPBadGateway()


def lien_tel(req, v):
    return f"{protocole(req)}://{req.host}/tv/t/{v.tel}"


async def direct(req, v):
    """Échanges en direct entre la TV, le téléphone et le programme."""
    role = "shell" if req.query.get("role", "shell") == "shell" and req.cookies.get(COOKIE) == v.id else "remote"
    ici = web.WebSocketResponse(heartbeat=25, max_msg_size=65536)
    await ici.prepare(req)
    ici.role = role
    v.ecrans.add(ici)
    try:
        async with req.app["http"].ws_connect(f"http://127.0.0.1:{v.port}/ws?role={role}") as tv:
            async def descendre():
                async for m in tv:
                    if m.type == WSMsgType.TEXT:
                        await ici.send_str(m.data)
                await ici.close()
            tache = asyncio.create_task(descendre())
            try:
                async for m in ici:
                    if m.type != WSMsgType.TEXT:
                        continue
                    try:
                        d = json.loads(m.data)
                        t = d.get("type")
                    except (ValueError, AttributeError):
                        continue
                    if role == "remote":
                        v.action = time.monotonic()
                    if t == "power" and d.get("action") == "poweroff":
                        req.app["taches"].append(asyncio.create_task(eteindre(v)))
                    elif t in ("mouse", "power", "toast"):          # la souris est dessinée par l'écran du visiteur
                        dire = m.data if t == "mouse" else json.dumps({"type": "toast", "text": MSG, "icon": "info"})
                        await asyncio.gather(*(e.send_str(dire) for e in list(v.ecrans) if e.role == "shell" and not e.closed), return_exceptions=True)
                    else:
                        await tv.send_str(m.data)
            finally:
                tache.cancel()
    except (ClientError, ConnectionResetError):
        pass
    finally:
        v.ecrans.discard(ici)
        if not ici.closed:
            await ici.close()
    return ici


async def demarrer(app):
    TMP.mkdir(parents=True, exist_ok=True)
    app["http"], app["taches"] = ClientSession(auto_decompress=False, timeout=ClientTimeout(total=None, sock_connect=5)), []
    app["fond"] = [asyncio.create_task(surveiller(app)), asyncio.create_task(preparer())]


async def arreter(app):
    for t in app["fond"]:
        t.cancel()
    await asyncio.gather(*(eteindre(v) for v in list(actifs)))
    await app["http"].close()


async def ecran_js(req):
    return web.FileResponse(ICI / "ecran.js", headers={"Cache-Control": "no-cache"})

app = web.Application(client_max_size=65536)
app.on_startup.append(demarrer)
app.on_cleanup.append(arreter)
app.add_routes([web.get("/tv/etat", api_etat), web.post("/tv/entrer", entrer), web.post("/tv/quitter", quitter),
                web.get("/tv/t/{code}", telephone), web.get("/tv/ecran.js", ecran_js), web.route("*", "/{tout:.*}", relais)])
if __name__ == "__main__":
    web.run_app(app, port=8090, access_log=None, print=None)
