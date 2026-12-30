"""L'espace Docs : menu à gauche, document au centre, sommaire à droite."""
from pathlib import Path

ICONES = {
    "accueil": '<path d="M4 11l8-7 8 7v9h-5v-6H9v6H4z"/>',
    "cle": '<path d="M12 3v11M8 10l4 4 4-4M5 16v4h14v-4"/>',
    "livre": '<path d="M12 6c-2-1.6-4.6-2-8-2v14c3.4 0 6 .4 8 2 2-1.6 4.6-2 8-2V4c-3.4 0-6 .4-8 2zM12 6v14"/>',
    "pdf": '<path d="M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6"/>',
    "tv": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
    "code": '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M13.5 5l-3 14"/>',
    "design": '<path d="M4 20l1-5L16 4l4 4L9 19zM13.5 6.500l4 4"/>',
    "api": '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M7 9l3 3-3 3M12.5 15.500h4.5"/>',
    "bouclier": '<path d="M12 3l7 3v5c0 5-3 8.5-7 10-4-1.5-7-5-7-10V6zM9 12l2 2 4-4"/>',
    "versions": '<circle cx="7" cy="6" r="2.5"/><circle cx="7" cy="18" r="2.5"/><circle cx="17" cy="9" r="2.5"/><path d="M7 8.500v7M17 11.500c0 3-4 3-8 4.5"/>',
    "aide": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.500a2.5 2.5 0 1 1 3.5 2.300c-.7.3-1 .8-1 1.700M12 16.800v.1"/>',
    "fleche": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "lien": '<path d="M14 4h6v6M20 4l-9 9M18 14v6H4V6h6"/>',
}
# dossier -> (icône, titre, description, document de la copie GitHub)
DOCS = {
    "docs/overview/": ("tv", "doc4_t", "doc4", "README.md"),
    "docs/development/": ("code", "doc5_t", "doc5", "docs/DEVELOPPEMENT.md"),
    "docs/design/": ("design", "doc6_t", "doc6", "docs/DESIGN.md"),
    "docs/api/": ("api", "doc7_t", "doc7", "docs/API.md"),
    "docs/security/": ("bouclier", "doc8_t", "doc8", "SECURITY.md"),
}
# « Utiliser la TV » mène à la page Guide du site
UTILISER = {
    "guide/#install": ("cle", "doc2_t", "doc2"),
    "guide/#mode": ("livre", "guide_t", "doc1"),
}
PDF = "/code/raw/docs/GUIDE.pdf"


def icone(n):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICONES[n]}</svg>'


def page(dossier, v):
    """Remplit v : doc_menu (à gauche), doc_tete, doc_outils (à droite) et doc_corps."""
    l = v["lang"]
    ici = lambda d: ' aria-current="page"' if d == dossier else ""

    def lien(d):
        ic, titre, _, source = DOCS[d]
        return f'<a href="/{l}/{d}"{ici(d)} data-doc="{source}">{icone(ic)}{v[titre]}</a>'
    autre = lambda u, ic, t: f'<a href="{u}">{icone(ic)}{t}</a>'
    v["doc_menu"] = "".join([
        f'<a href="/{l}/docs/"{ici("docs/")}>{icone("accueil")}{v["doc_accueil"]}</a>',
        f'<a class="vers" href="/{l}/guide/" data-doc="docs/INSTALL.md">{v["doc_a"]}{icone("fleche")}</a>',
        f'<p>{v["doc_b"]}</p>', *map(lien, DOCS),
        f'<p>{v["menu_res"]}</p>', autre(f"/{l}/news/", "versions", v["menu_vers"]), autre(f"/{l}/download/", "cle", v["menu_dl"]),
        autre(f"/{l}/help/", "aide", v["menu_aide"]), autre(v["depot"], "lien", "GitHub")])
    v["doc_outils"] = ""
    if dossier == "docs/":
        v["doc_ici"] = v["doc_accueil"]
        v["doc_tete"] = (f'<div class="doc-une"><div><h1>{v["menu_doc"]}</h1><p class="chapeau">{v["doc_p"]}</p></div>'
                         '<img src="/static/img/docs-visuel.webp" alt="" width="1600" height="1180"></div>')

        def carte(n, u, ic, t, x):
            return f'<a class="carte g{n}" href="{u}"><span>{icone(ic)}</span><b>{t}</b><small>{x}</small></a>'
        cartes = lambda ds, n: [carte(n + i, f"/{l}/{d}", ic, v[t], v[x]) for i, (d, (ic, t, x, *_)) in enumerate(ds.items())]
        cadre = lambda i, ic, t, x, c: f'<section class="cadre-doc"><h2 id="{i}">{icone(ic)}{t}</h2><p>{x}</p><div>{"".join(c)}</div></section>'
        v["doc_corps"] = (
            cadre("utiliser", "tv", v["doc_a"], v["doc_a_p"], cartes(UTILISER, 1) + [carte(3, PDF, "pdf", v["guide"], v["doc3"])])
            + cadre("comprendre", "code", v["doc_b"], v["doc_b_p"], cartes(DOCS, 4) + [carte(9, f"/{l}/news/", "versions", v["menu_vers"], v["vers_p"])]))
        return
    _, titre, desc, source = DOCS[dossier]
    v["doc_ici"] = v[titre]
    v["doc_tete"] = f'<h1>{v[titre]}</h1><p class="chapeau">{v[desc]}</p>'
    if l != "fr":
        v["doc_tete"] += f'<p class="doc-fr">{v["doc_fr"]}</p>'
    v["doc_outils"] = (f'<div class="outils-doc"><button type="button" class="btn clair" data-md="/code/raw/{source}" data-fait="{v["doc_copie"]}">{v["doc_md"]}</button>'
                       f'<a class="btn clair" href="{v["depot"]}/blob/main/{source}">GitHub</a></div>')
    corps = f'<div class="md" lang="fr" data-source><p class="attente">{v["vide"]}</p></div>'
    ordre = list(DOCS)
    i = ordre.index(dossier)
    voisin = lambda d, c, t: f'<a class="{c}" href="/{l}/{d}"><small>{t}</small>{v[DOCS[d][1]]}</a>'
    v["doc_corps"] = corps + '<nav class="doc-suite">' + (voisin(ordre[i - 1], "avant", v["doc_avant"]) if i else "") + (voisin(ordre[i + 1], "apres", v["doc_apres"]) if i + 1 < len(ordre) else "") + "</nav>"
