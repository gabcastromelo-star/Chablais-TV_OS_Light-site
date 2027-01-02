"""Propositions de traduction reçues de la page Contribution. Aucune n'est publiée toute seule :
elles attendent dans la page privée, onglet « Traductions »."""
import json, os, re, secrets, threading, time
from pathlib import Path

DOSSIER = Path(os.environ.get("MESSAGES", "/messages")) / "traductions"
REGLAGES = Path(os.environ.get("REGLAGES", "/reglages"))
TEXTES = Path(os.environ.get("DATA", "/data")) / "www/raw"      # copie de GitHub
JOURS = max(1, int(os.environ.get("CONTACT_JOURS") or 180))
NOMS = {"fr": "Français", "en": "Anglais", "de": "Allemand", "it": "Italien", "es": "Espagnol", "pt": "Portugais", "nl": "Néerlandais", "zh": "Chinois"}
PAR_HEURE, PAR_ENVOI, MAXIMUM, TAILLE = 30, 50, 3000, 200000    # tous visiteurs confondus : aucune adresse IP n'est regardée
recus, verrou = [], threading.Lock()
source = lambda cle: re.sub(r"^[^:{}]*::", "", cle)
reperes = lambda t: sorted(re.findall(r"\{\w+\}|</?b>|<br>", t))
# ni caractère de contrôle, ni caractère invisible qui retourne le texte
propre = lambda t: "".join(c for c in t if c == "\n" or c.isprintable()).strip()


def textes(langue):
    f = TEXTES / ("shell/langues/en.json" if langue in ("fr", "en") else f"langues/{langue}.json")
    d = json.loads(f.read_text(encoding="utf-8"))
    return {k: source(k) for k in d} if langue == "fr" else d


def rangees():
    return sorted(DOSSIER.glob("*.json"))


def lire(f):
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):                   # effacée entre-temps
        return None


def ecrire(f, p):
    provisoire = f.with_suffix(".tmp")
    provisoire.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
    provisoire.replace(f)


def nettoyer():
    for f in rangees():
        # la date est dans le nom du fichier
        try:
            age = time.time() - time.mktime(time.strptime(f.stem[:15], "%Y%m%d-%H%M%S"))
        except ValueError:
            continue
        if age > JOURS * 86400:
            f.unlink(missing_ok=True)


def verifier(corps):
    """Les propositions valables, None si l'envoi est refusé, ou False si un robot a rempli le champ caché."""
    try:
        d = json.loads(corps)
        if d.get("site_web"):
            return False
        liste, connus, numeros, bonnes = d["propositions"], {}, {}, []
        if not isinstance(liste, list) or not 1 <= len(liste) <= PAR_ENVOI:
            return None
        for p in liste:
            l, cle, texte, remarque = p["l"], p["cle"], propre(p["texte"]), propre(str(p.get("remarque") or ""))
            if l not in NOMS:
                return None
            if l not in connus:
                connus[l] = textes(l)
                numeros[l] = {k: n for n, k in enumerate(connus[l], 1)}
            avant = connus[l].get(cle)
            if avant is None or not 1 <= len(texte) <= 1500 or len(remarque) > 300 or reperes(texte) != reperes(avant):
                return None
            if texte != avant:
                bonnes.append({"date": time.strftime("%Y-%m-%d %H:%M"), "langue": l, "numero": numeros[l][cle], "cle": cle, "avant": avant, "texte": texte,
                               "remarque": remarque})
        return bonnes or None
    except (ValueError, KeyError, TypeError, AttributeError, OSError, RecursionError):
        return None


def recevoir(corps):
    if (REGLAGES / "contribution-ferme").exists():
        return False
    liste = verifier(corps)
    if liste is None:
        return False
    if liste is False:
        return True                                 # le robot croit avoir réussi
    with verrou:
        recus[:] = [t for t in recus if time.time() - t < 3600]
        if len(recus) >= PAR_HEURE:
            return False
        try:
            DOSSIER.mkdir(exist_ok=True)
            nettoyer()
            if len(rangees()) + len(liste) > MAXIMUM:
                return False
            for p in liste:
                ecrire(DOSSIER / (time.strftime("%Y%m%d-%H%M%S-") + secrets.token_hex(4) + ".json"), p)
        except OSError as e:
            print("Proposition non enregistrée :", type(e).__name__, flush=True)
            return False
        recus.append(time.time())
    print(len(liste), "proposition(s) de traduction reçue(s).", flush=True)
    return True


def toutes():
    return [(f, p) for f in rangees() if (p := lire(f))]


def rapport():
    """Toutes les propositions : un fichier texte à donner à qui corrige les langues du système."""
    tout, lignes = [p for _, p in toutes()], []
    for l, nom in NOMS.items():
        groupe = [p for p in tout if p["langue"] == l]
        if groupe:
            lignes.append(f"\n===== {nom} ({l}) : {len(groupe)} =====\n")
        for p in groupe:
            champs = [("Numéro", f"#{p['numero']}"), ("Français", source(p["cle"])), ("Clé", p["cle"] if p["cle"] != source(p["cle"]) else ""),
                      ("Aujourd'hui", p["avant"] if l != "fr" else ""), ("Proposition", p["texte"]), ("Remarque", p["remarque"])]
            lignes += [f"{a} : " + b.replace("\n", "\n    ") for a, b in champs if b] + [""]
    return "\n".join(["Chablais TV OS Light : propositions de traduction", f"{time.strftime('%d.%m.%Y')} · total : {len(tout)}", *lignes]).encode()


def effacer(jusqua):
    """Jusqu'à la dernière affichée : une proposition arrivée entre-temps reste."""
    for f in rangees():
        if f.stem <= jusqua:
            f.unlink(missing_ok=True)
