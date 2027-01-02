"""Fabrique une page par langue : python construire.py <dossier de sortie>"""
import hashlib, html, json, os, re, sys
from pathlib import Path

import markdown

import graphiques
from docs import DOCS, page as page_docs

ICI = Path(__file__).parent
# change dès qu'un style ou un script change : le navigateur ne garde jamais l'ancien
VERSION = hashlib.sha256(b"".join(f.read_bytes() for f in sorted((ICI / "static").glob("*.[cj]s*")))).hexdigest()[:8]
ORDRE = ["en", "fr", "de", "it", "es", "pt", "nl", "zh"]
JOURS = str(max(1, int(os.environ.get("CONTACT_JOURS") or 180)))      # messages du formulaire, comme dans contact/messages.py
DEPOT = "https://github.com/" + os.environ.get("DEPOT", "gabcastromelo-star/Chablais-TV_OS_Light")


# dossier de la page -> (fichier, libellé du menu, titre, description)
PAGES = {
    "": ("accueil", None, None, "description"),
    "apps/": ("apps", "menu_apps", "menu_apps", "apps_p"),
    "remote/": ("remote", "menu_tel", "menu_tel", "tel_p"),
    "demo/": ("demo", "menu_demo", "demo_t", "demo_p"),
    "guide/": ("guide", "menu_guide", "guide_t", "guide_p"),
    "docs/": ("docs", "menu_doc", "menu_doc", "doc_p"),
    **{d: ("docs", None, titre, desc) for d, (_, titre, desc, _) in DOCS.items()},
    "news/": ("news", "menu_vers", "vers_t", "vers_p"),
    "download/": ("download", "menu_dl", "dl_t", "dl_p"),
    "help/": ("help", None, "menu_aide", "aide_p"),
    "contribution/": ("contribution", "k_t", "k_t", "k_p"),
    "contact/": ("contact", "c_t", "c_t", "c_p"),
    "privacy/": ("privacy", None, "conf_t", "conf_p"),
}
EMPREINTES = {}
RESSOURCES = ("guide/", "docs/", "news/", "download/")     # rangées sous « Ressources » dans le menu
CONTRIBUER = ("contribution/", "contact/")                 # et sous « Contribuer »


def fraiches(page):
    """Images, vidéos, styles et scripts : leur adresse change avec leur contenu, le navigateur ne montre jamais l'ancienne."""
    def adresse(m):
        f = ICI / m[1]
        return f'/{m[1]}?v={EMPREINTES.setdefault(m[1], hashlib.sha256(f.read_bytes()).hexdigest()[:8])}"' if f.is_file() else m[0]
    def petite(m):
        """Une image qui a sa version de 800 pixels (nom-800.webp) : les téléphones prennent celle-là."""
        d, nom, l = m[1] or "", m[2], re.search(r' width="(\d+)"', m[0])
        if not l or not (ICI / f"static/img/{nom}-800.webp").is_file():
            return m[0]
        a = lambda n: adresse(re.match(r"/(.*)", f"/static/img/{n}.webp"))[:-1]
        # « 50vw » : un téléphone a deux ou trois pixels par point, l'image de 800 lui suffit
        return m[0].replace(f" {d}src=", f' {d}srcset="{a(nom + "-800")} 800w, {a(nom)} {l[1]}w" {d}sizes="(max-width:760px) 50vw, 100vw" {d}src=', 1)
    page = re.sub(r'/(static/[\w./-]+\.(?:webp|png|jpg|mp4|css|js))(?:\?v=[^"]*)?"', adresse, page)
    return re.sub(r'<img\b[^>]*? (data-)?src="/static/img/([\w.-]+)\.webp[^"]*"[^>]*>', petite, page)


def insecable(t):
    """En français, « : ; ? ! » ne passent jamais seuls à la ligne."""
    return re.sub(r" (?=[:;?!»](?:\s|$|<|\)))|(?<=«) ", "\u00a0", t)


def manuel(texte):
    """Le guide en HTML et son sommaire (un lien par grande partie)."""
    h, titres = markdown.markdown(texte, extensions=["tables", "sane_lists"]), []

    def titre(m):
        titres.append(m[1])
        return f'<h2 id="s{len(titres)}">{m[1]}</h2>'
    h = re.sub(r"<h2>(.*?)</h2>", titre, h).replace("<img ", '<img loading="lazy" width="1600" height="900" ')
    h = re.sub(r'width="1600" height="900" (alt="[^"]*" src="/static/img/telecommande)', r'width="601" height="1300" \1', h)
    return h, "".join(f'<a href="#s{i}">{t}</a>' for i, t in enumerate(titres, 1))


def main(sortie):
    lire = lambda n: (ICI / n).read_text(encoding="utf-8")
    base, textes = lire("base.html"), {l: json.loads(lire(f"textes/{l}.json")) for l in ORDRE}
    adresse, contact = os.environ.get("ADRESSE", "").rstrip("/"), os.environ.get("CONTACT", "").strip()
    sigle = lambda l: "中" if l == "zh" else l.upper()
    code = lambda l: "zh-Hans" if l == "zh" else l
    activite = json.loads(lire("notes/activite.json"))
    for l, t in textes.items():
        if l == "fr":
            t = {k: insecable(x) for k, x in t.items()}
        v = {k: html.escape(x) for k, x in t.items()}
        for k in ("ordi_o1", "ordi_o2", "ordi_o3", "ordi_o4"):
            v[k] = re.sub(r"\*(.+?)\*", r"<b>\1</b>", v[k])
        # accueil : la photo du propriétaire si elle existe, sinon un écran dessiné
        photo = Path(__file__).parent / "static/img/photo-imac.webp"
        v["photo"] = '<img class="photo" src="/static/img/photo-imac.webp" alt="" loading="lazy">' if photo.exists() else '<div class="poste" aria-hidden="true"><span><img src="/static/img/accueil.webp" alt="" width="1600" height="900" loading="lazy"></span><i></i></div>'
        v["h1"] = t["h1"]                              # contient <em>
        v["lang"], v["lang_html"], v["depot"] = l, code(l), DEPOT
        v["contact_html"] = f'{v["contact"]}<a href="mailto:{html.escape(contact)}">{html.escape(contact)}</a>' if contact else ""
        # politique de confidentialité : le nom du responsable, sinon le compte GitHub du projet
        politique = lire(f"confidentialite/{l}.md")
        politique = markdown.markdown(insecable(politique) if l == "fr" else politique, extensions=["sane_lists"])
        responsable = os.environ.get("RESPONSABLE", "").strip() or DEPOT.rstrip("/").split("/")[-2]
        ecrire = f'<a href="/{l}/contact/">{v["c_t"]}</a>'
        if mail := html.escape(os.environ.get("EMAIL_DONNEES", "").strip() or contact):
            ecrire = f'<a href="mailto:{mail}">{mail}</a> ({ecrire})'
        v["conf"] = politique.replace("RESPONSABLE", html.escape(responsable)).replace("CONTACT", ecrire).replace("JOURS", JOURS)
        v["v"] = VERSION
        v["version_site"] = html.escape((ICI.parent / "VERSION").read_text(encoding="utf-8").strip())
        # la même annonce dans les autres langues du site
        v["bientot_autres"] = "".join(f'<li lang="{code(x)}">{html.escape(textes[x]["bientot"])}</li>' for x in ORDRE if x != l)
        v["sigle"] = sigle(l)
        v["manuel"], v["sommaire"] = manuel(insecable(lire("guide/fr.md")) if l == "fr" else lire(f"guide/{l}.md"))
        graphiques.ajouter(v)
        # le document d'installation ; en français, site.js le remplace par la version à jour de la copie GitHub
        notice = lire(f"install/{l}.md").replace("](GUIDE.pdf)", "](/code/raw/docs/GUIDE.pdf)")
        notice = re.sub(r"\$\\color\{[^}]*\}\{\\textsf\{\\textbf\{([^}]*)\}\}\}\$", r"**\1**", re.sub(r"(?m)^# .*$", "", notice))
        v["installer"] = manuel(insecable(notice) if l == "fr" else notice)[0]
        v["installer"] = v["installer"].replace('id="s', 'id="i')     # le mode d'emploi, sur la même page, a déjà s1, s2…
        # traductions lues par versions.js ; le français vient toujours de GitHub
        traduit = {"versions": {f.name[:-len(f".{l}.md")]: markdown.markdown(f.read_text(encoding="utf-8"), extensions=["sane_lists"]) for f in (ICI / "notes").glob(f"*.{l}.md")},
                   "images": sorted(f.stem[8:] for f in (ICI / "static/img").glob("version-*.webp")),
                   "activite": {fr: x[l] for fr, x in activite.items() if l in x}}
        (Path(sortie) / l).mkdir(parents=True, exist_ok=True)
        (Path(sortie) / l / "notes.json").write_text(json.dumps(traduit, ensure_ascii=False), encoding="utf-8")
        (Path(sortie) / l / "attente.html").write_text(re.sub(r"\{\{(\w+)\}\}", lambda m: v[m[1]], lire("attente.html")), encoding="utf-8")
        for dossier, (fichier, _, titre, desc) in PAGES.items():
            ici = lambda oui: ' aria-current="page"' if oui else ""
            rubrique = "docs/" if fichier == "docs" else dossier
            v["docs_marque"] = f'<a class="docs-marque" href="/{l}/docs/">Docs</a>' if fichier == "docs" else ""
            if fichier == "docs":
                page_docs(dossier, v)
            lien_menu = lambda d: f'<a href="/{l}/{d}"{ici(d == rubrique)}>{v[PAGES[d][1]]}</a>'
            v["menu"] = "".join(lien_menu(d) for d in PAGES if PAGES[d][1] and d not in (*RESSOURCES, *CONTRIBUER))
            for nom, groupe in (("menu_res", RESSOURCES), ("menu_part", CONTRIBUER)):
                v["menu"] += f'<div class="res"><button type="button" aria-expanded="false"{ici(rubrique in groupe)}>{v[nom]}</button><div>{"".join(map(lien_menu, groupe))}</div></div>'
            v["langues"] = "".join(f'<a href="/{x}/{dossier}" lang="{code(x)}" title="{textes[x]["nom"]}"{ici(x == l)}>{sigle(x)}</a>' for x in ORDRE)
            v["alternates"] = "\n".join(f'<link rel="alternate" hreflang="{code(x)}" href="{adresse}/{x}/{dossier}">' for x in ORDRE) if adresse else ""
            if adresse:          # l'image et l'adresse montrées quand on partage un lien doivent être complètes
                v["alternates"] += f'\n<link rel="alternate" hreflang="x-default" href="{adresse}/en/{dossier}">\n<link rel="canonical" href="{adresse}/{l}/{dossier}">\n<meta property="og:url" content="{adresse}/{l}/{dossier}">\n<meta property="og:image" content="{adresse}/static/img/partage.jpg">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">'
            v["titre_page"] = f"{v[titre]} – Chablais TV OS Light" if titre else v["titre"]
            v["desc_page"] = v[desc]
            v["script"] = '<script src="/static/versions.js?v=' + VERSION + '" defer></script>' if fichier == "news" else f'<script src="/static/{fichier}.js?v={VERSION}" defer></script>' if fichier in ("demo", "remote", "docs", "contact", "contribution") else ""
            page = base.replace("{{contenu}}", lire(f"pages/{fichier}.html"))
            d = Path(sortie) / l / dossier
            d.mkdir(parents=True, exist_ok=True)
            (d / "index.html").write_text(fraiches(re.sub(r"\{\{(\w+)\}\}", lambda m: v[m[1]], page)), encoding="utf-8")
            # montrée à la place quand la page est fermée depuis la gestion du site
            if fichier in ("demo", "contact", "contribution"):
                v["script"] = ""
                page = base.replace("{{contenu}}", f'<section class="tete"><h1>{{{{{titre}}}}}</h1><p class="chapeau">{{{{{fichier}_ferme}}}}</p></section>')
                (d / "ferme.html").write_text(fraiches(re.sub(r"\{\{(\w+)\}\}", lambda m: v[m[1]], page)), encoding="utf-8")

        # page introuvable : le menu, sans page en cours, et les langues mènent à l'accueil
        v["docs_marque"], v["alternates"], v["titre_page"], v["desc_page"] = "", "", f"{v['perdu_t']} – Chablais TV OS Light", v["perdu_p"]
        v["langues"] = "".join(f'<a href="/{x}/" lang="{code(x)}" title="{textes[x]["nom"]}"{' aria-current="page"' if x == l else ""}>{sigle(x)}</a>' for x in ORDRE)
        v["script"] = f'<link rel="stylesheet" href="/static/404.css?v={VERSION}">'
        page = base.replace("{{contenu}}", lire("404.html"))
        (Path(sortie) / l / "404.html").write_text(fraiches(re.sub(r"\{\{(\w+)\}\}", lambda m: v[m[1]], page)), encoding="utf-8")

    # moteurs de recherche : ce qu'ils peuvent lire, et la liste des pages (il faut l'adresse publique)
    robots = "User-agent: *\n" + "".join(f"Disallow: {x}\n" for x in ("/code/d/", "/code/f/", "/code/raw/", "/fichiers/", "/api/", "/tv/", "/ecran", "/remote/"))
    if adresse:
        robots += f"\nSitemap: {adresse}/sitemap.xml\n"
        autres = lambda d: "".join(f'<xhtml:link rel="alternate" hreflang="{code(x)}" href="{adresse}/{x}/{d}"/>' for x in ORDRE)
        (Path(sortie) / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "".join(f"<url><loc>{adresse}/{l}/{d}</loc>{autres(d)}</url>\n" for d in PAGES for l in ORDRE) + "</urlset>\n", encoding="utf-8")
    (Path(sortie) / "robots.txt").write_text(robots, encoding="utf-8")

    # le style du site : une feuille ajoutée par-dessus la feuille commune
    (Path(sortie) / "style.css").write_bytes((ICI / "styles/normal.css").read_bytes())


main(sys.argv[1])
