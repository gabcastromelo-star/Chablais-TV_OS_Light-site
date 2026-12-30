"""Les graphiques de la page Guide. Tout vient du guide : ne rien y écrire qui n'y soit pas."""
import re

FOND = ('<defs><linearGradient id="{i}f" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{c}"/><stop offset=".55" stop-color="#f8f6ec"/><stop offset="1" stop-color="#ffd8bb"/></linearGradient>'
        '<linearGradient id="{i}v" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#4fd694"/><stop offset="1" stop-color="#1d9152"/></linearGradient>'
        '<linearGradient id="{i}o" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ffab66"/><stop offset="1" stop-color="#ec6b1c"/></linearGradient></defs>'
        '<rect width="300" height="170" rx="18" fill="url(#{i}f)"/>')
CLE = '<rect width="66" height="34" rx="9" fill="url(#{i}v)"/><rect x="66" y="6" width="24" height="22" rx="2" fill="#a9b8ae"/><path d="M72 13h5M72 21h5" stroke="#46574c" stroke-width="4"/><circle cx="13" cy="17" r="4" fill="#0f2a1c"/>'
ECRAN = '<rect width="136" height="88" rx="10" fill="#17201b"/><rect x="6" y="6" width="124" height="70" rx="5" fill="{f}"/><path d="M56 88h24l5 20H51z" fill="#8b9a90"/><rect x="38" y="106" width="60" height="6" rx="3" fill="#5f6f65"/>'
MONTS = '<circle cx="92" cy="28" r="9" fill="#ff8a3d"/><path d="M12 76L42 38l17 20 12-14 32 32z" fill="#2fb36b"/>'


def etape(i, c, dessin):
    return f'<svg class="g-etape" viewBox="0 0 300 170" aria-hidden="true">{(FOND + dessin).replace("{i}", i).replace("{c}", c)}</svg>'


def barre(mini, conseil, unite, v):
    """Le minimum dans le conseillé, à l'échelle."""
    p = mini * 100 / conseil
    return (f'<svg class="g-barre" width="100%" height="46" aria-hidden="true"><rect width="100%" height="14" rx="7" class="clair"/><rect width="{p:g}%" height="14" rx="7" class="plein"/>'
            f'<text x="{p:g}%" y="38" text-anchor="end">{mini} {unite}</text><text x="100%" y="38" text-anchor="end">{conseil} {unite}</text></svg>')


def ajouter(v):
    v["g_etape1"] = etape("ga", "#a9ecc8", '<path d="M42 38h40l18 18v76H42z" fill="#fff" stroke="#cfe0d5" stroke-width="2"/><path d="M82 38v18h18" fill="#dcebe1"/><text x="71" y="102" text-anchor="middle" font-size="22" font-weight="700" fill="#136b3b">ISO</text>'
                          '<path d="M120 86h32m-11-11l11 11-11 11" fill="none" stroke="#ec6b1c" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>' + f'<g transform="translate(172 69)">{CLE}</g>')
    v["g_etape2"] = etape("gb", "#a6e3ea", f'<g transform="translate(120 26)">{ECRAN.format(f="#0f2a1c")}<circle cx="68" cy="41" r="17" fill="none" stroke="#4fd694" stroke-width="5" stroke-dasharray="76 30" stroke-linecap="round"/></g><g transform="translate(24 62)">{CLE}</g>'
                          '<g font-size="15" font-weight="700" text-anchor="middle" fill="#18261e"><rect x="26" y="112" width="42" height="32" rx="7" fill="#fff" stroke="#cfe0d5" stroke-width="2"/><text x="47" y="133">Alt</text><rect x="74" y="112" width="42" height="32" rx="7" fill="#fff" stroke="#cfe0d5" stroke-width="2"/><text x="95" y="133">F12</text></g>')
    v["g_etape3"] = etape("gc", "#ffd9b0", f'<g transform="translate(34 26)">{ECRAN.format(f="#e9f8ef")}{MONTS}</g>'
                          '<path d="M180 82h22m-9-9l9 9-9 9" fill="none" stroke="#ec6b1c" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/><rect x="214" y="44" width="56" height="78" rx="9" fill="#33443a"/><circle cx="242" cy="74" r="19" fill="#dfeee6"/><circle cx="242" cy="74" r="6" fill="#33443a"/><circle cx="268" cy="118" r="17" fill="url(#gcv)"/><path d="M260 118l6 6 10-11" fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>')
    v["g_ram"], v["g_disque"] = barre(2, 4, v["g_go"], v), barre(16, 64, v["g_go"], v)
    v["g_legende"] = f'<p class="g-leg"><i class="plein"></i>{v["g_min"]}<i class="clair"></i>{v["g_cons"]}</p>'
    touches = (("Mac", "Alt ⌥"), ("Dell, Lenovo, Acer", "F12"), ("HP", "F9"), ("Asus", "F8"))
    v["g_touches"] = f'<figure class="graph"><figcaption>{v["g_touche"]}</figcaption><ul class="g-touches">' + "".join(f"<li><kbd>{k}</kbd>{m}</li>" for m, k in touches) + "</ul></figure>"

    ondes = "".join(f'<path d="M{450 - r * .7071:.1f} {100 - r * .7071:.1f}A{r} {r} 0 0 1 {450 + r * .7071:.1f} {100 - r * .7071:.1f}"/>' for r in (24, 45, 66))
    liaison = (f'<figure class="graph g-liaison"><svg viewBox="0 0 900 300" role="img" aria-label="{v["g_wifi"]}"><defs><clipPath id="ge"><rect x="532" y="26" width="336" height="189" rx="8"/></clipPath><clipPath id="gt"><rect x="90" y="18" width="122" height="264" rx="16"/></clipPath></defs>'
               '<rect x="82" y="10" width="138" height="280" rx="24" class="coque"/><image href="/static/img/telecommande.webp" x="90" y="18" width="122" height="264" clip-path="url(#gt)" preserveAspectRatio="xMidYMin slice"/>'
               '<rect x="520" y="14" width="360" height="228" rx="16" class="coque"/><image href="/static/img/accueil.webp" x="532" y="26" width="336" height="189" clip-path="url(#ge)"/><path d="M676 242h48l8 34h-64z" fill="#8b9a90"/><rect x="630" y="274" width="140" height="9" rx="4.5" fill="#6d7d73"/>'
               f'<path class="fil" d="M240 150H500"/><g class="ondes" transform="translate(-80 20)">{ondes}<circle cx="450" cy="100" r="7"/></g><text x="370" y="196" text-anchor="middle">{v["g_wifi"]}</text></svg>'
               f'<ul><li>{v["tel1"]}</li><li>{v["tel2"]}</li><li>{v["tel3"]}</li></ul></figure>')

    reperes = ((445, 55), (85, 165), (40, 600), (40, 775), (40, 950), (40, 1125))
    pastilles = "".join(f'<circle cx="{x}" cy="{y}" r="34"/><text x="{x}" y="{y + 14}" text-anchor="middle">{n}</text>' for n, (x, y) in enumerate(reperes, 1))
    remote = (f'<figure class="graph g-remote"><svg viewBox="-24 -24 649 1348" role="img" aria-label="{v["menu_tel"]}"><rect x="-24" y="-24" width="649" height="1348" rx="86" class="coque"/><clipPath id="gr"><rect width="601" height="1300" rx="64"/></clipPath>'
              f'<image href="/static/img/telecommande.webp" width="601" height="1300" clip-path="url(#gr)"/><g class="reperes">{pastilles}</g></svg><ol>' + "".join(f'<li>{v[f"g_r{n}"]}</li>' for n in range(1, 7)) + "</ol></figure>")

    m = re.sub(r'<p><img[^>]*telecommande\.webp"[^>]*></p>', "", v["manuel"])     # remplacée par la télécommande légendée
    for motif, bloc in ((r'(<h2 id="s4">.*?</h2>)', lambda x: x[1] + liaison), (r'(<h2 id="s5">.*?</h2>)', lambda x: x[1] + remote)):
        m, n = re.subn(motif, bloc, m, count=1, flags=re.S)
        assert n, f"graphique sans place dans le guide : {motif}"
    v["manuel"] = m
