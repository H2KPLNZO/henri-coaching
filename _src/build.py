#!/usr/bin/env python3
"""Fabrique les pages du site à partir de la maquette (_src/maquette-corps.html + _src/maquette.css).

Usage : python3 _src/build.py   (depuis la racine du dépôt)
Une page par situation, chacune avec son titre et sa description ; plan du site et robots.txt.
Le dossier _src n'est pas mis en ligne (.vercelignore).
"""
import os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "_src")
BASE = "https://henri.decapele.com"
CAL = "henri-de-capele/30min"   # page de rendez-vous Cal.com
BOOK = "https://cal.com/" + CAL
# phrases de « Tu te reconnais ? » -> page de rendez-vous avec la raison déjà cochée
# (question Cal.com d'identifiant « raison », choix = la phrase mot pour mot)
RAISONS = {
    "epuise": "Je me sens épuisé. Je ne sais pas trop pourquoi.",
    "ennui": "Je m'ennuie. J'ai plus envie. J'ai l'impression d'être devenu un robot en pilote automatique.",
    "heureux": "Ma boîte fonctionne bien, j'ai une maison qui me plaît. J'ai tout fait pour être heureux. Et pourtant.",
    "arranger": "J'essaie d'arranger tout le monde. C'est épuisant.",
    "mail": "Je relis un mail six fois avant de l'envoyer.",
}
LINKEDIN = "https://www.linkedin.com/in/henridecapele"
SUFFIX = " | Henri de Capèle, coach"

# identifiant de la vue dans la maquette -> (adresse, titre, description)
PAGES = {
    "accueil": ("/", "Henri de Capèle, coach de dirigeants et d'entrepreneurs à Montpellier",
        "Tu te sens fatigué. Tu t'ennuies. Et c'est toujours pas ça. Coach de dirigeants et d'entrepreneurs, à Montpellier et à distance. 30 minutes pour en parler, offertes et sans engagement."),
    "gout": ("/ennui", "Je m'ennuie, je continue parce que ça paye" + SUFFIX,
        "Ton activité fonctionne, et t'as plus envie. L'envie est toujours là. Ensemble, on regarde ce qui te donne de l'énergie, ce qui t'en prend, et ce dont tu as vraiment envie."),
    "heureux": ("/tout-pour-etre-heureux", "J'ai tout pour être heureux, mais je suis pas heureux" + SUFFIX,
        "Sur le papier, tout va bien, et ça ne suffit pas. Ensemble, on regarde ce qui te donne de l'énergie, ce qui t'en prend, et ce dont tu as vraiment envie."),
    "epuise": ("/epuise", "Je suis épuisé, mais je continue" + SUFFIX,
        "Tu tiens, en mode automatique, et le soir il ne reste plus rien. Ensemble, on identifie ce qui remplit ta réserve, et ce qui la vide sans que tu t'en rendes compte."),
    "oui": ("/oui-a-tout", "Je dis oui à tout, et je finis tard" + SUFFIX,
        "Tu fais tout toi-même, souvent tard le soir. Ensemble, on regarde où tu voudrais poser une limite, et on trie ce que tu gardes, ce que tu transmets, ce dont tu te sépares."),
    "autres": ("/les-autres-d-abord", "Je pense d'abord aux autres" + SUFFIX,
        "Tu relis un mail six fois avant de l'envoyer. Tu réponds « ce que tu veux ». Ensemble, on prend le temps d'écouter ce dont tu as envie, et on regarde où tu voudrais poser une limite."),
    "comment": ("/comment-ca-se-passe", "Comment ça se passe : étapes et tarifs" + SUFFIX,
        "On commence par 30 minutes pour parler de ce qui t'amène. Puis l'Entretien Entreprenance (650 €) et, si tu veux continuer, une à deux séances par mois."),
    "outils": ("/outils", "Les outils et la matrice de décision" + SUFFIX,
        "Le feu, la réserve, la boussole, la balance : quatre mots qu'on utilisera ensemble. Et une matrice de décision à essayer sur une activité de ta semaine."),
    "qui": ("/qui-je-suis", "Qui je suis" + SUFFIX,
        "Entrepreneur et coach d'entrepreneurs. Pendant 25 ans, ma passion, c'était l'innovation et les nouvelles technologies. Ma méthode : je pars de ton énergie. À Montpellier et à distance."),
    "contact": ("/contact", "On en parle ? 30 minutes, offertes et sans engagement" + SUFFIX,
        "Choisis un créneau de 30 minutes, au téléphone ou en visio, pour parler de ce qui t'amène. Offert et sans engagement."),
}
URL = {k: v[0] for k, v in PAGES.items()}

def contact(raison=None):
    """Page de rendez-vous : les phrases en boutons à choisir (plusieurs possibles), puis le calendrier Cal.com
    qui reçoit le choix dans la question d'identifiant « raison »."""
    if raison:
        tete = '<h1 class="t">Tu veux en parler ?</h1>'
    else:
        tete = '<span class="eyebrow">Prendre rendez-vous</span><h1 class="t">Qu\'est-ce qui t\'amène ?</h1>'
    boutons = "\n".join(
        f'<li><button type="button" aria-pressed="{"true" if k == raison else "false"}">« {v} »</button></li>'
        for k, v in RAISONS.items())
    # par le bouton « On en parle ? » : le calendrier tout de suite, la question vient dans le formulaire Cal.com
    choix = (f'''<ul class="sits raisons" id="raisons">
{boutons}
</ul>
<p class="muted or" style="margin-top:-6px">Tu peux en choisir plusieurs, ou aucune.</p>''' if raison
             else '<ul id="raisons" hidden></ul>')
    return f"""<section style="padding-block:clamp(28px,5vw,48px)"><div class="wrap stack" style="gap:16px;max-width:900px">
{tete}
<p class="offert">Offert et sans engagement.</p>
<p class="muted">On en parle pendant 30 minutes, au téléphone ou en visio. Même si ta question est encore floue.</p>
{choix}
<div class="resa" id="cal-rdv"></div>
<script>
(function (C, A, L) {{ let p = function (a, ar) {{ a.q.push(ar); }}; let d = C.document; C.Cal = C.Cal || function () {{ let cal = C.Cal; let ar = arguments; if (!cal.loaded) {{ cal.ns = {{}}; cal.q = cal.q || []; d.head.appendChild(d.createElement("script")).src = A; cal.loaded = true; }} if (ar[0] === L) {{ const api = function () {{ p(api, arguments); }}; const namespace = ar[1]; api.q = api.q || []; if (typeof namespace === "string") {{ cal.ns[namespace] = cal.ns[namespace] || api; p(cal.ns[namespace], ar); p(cal, ["initNamespace", namespace]); }} else p(cal, ar); return; }} p(cal, ar); }}; }})(window, "https://app.cal.com/embed/embed.js", "init");
Cal("init", "rdv", {{origin: "https://app.cal.com"}});
(function () {{
  var liste = document.getElementById("raisons"), boite = document.getElementById("cal-rdv"), attente;
  function choisies() {{
    return Array.prototype.map.call(liste.querySelectorAll('button[aria-pressed="true"]'), function (b) {{
      return b.textContent.replace(/^« *| *»$/g, "");
    }});
  }}
  function lienSecours(c) {{
    var secours = document.getElementById("cal-secours");
    if (secours) secours.href = "{BOOK}" + (c.length ? "?" + c.map(function (x) {{ return "raison=" + encodeURIComponent(x); }}).join("&") : "");
  }}
  function afficher() {{
    var config = {{layout: "month_view"}}, c = choisies();
    if (c.length) config.raison = c;
    boite.innerHTML = "";
    lienSecours(c);
    Cal.ns.rdv("inline", {{elementOrSelector: "#cal-rdv", config: config, calLink: "{CAL}"}});
    Cal.ns.rdv("ui", {{theme: "auto", hideEventTypeDetails: true, layout: "month_view", cssVarsPerTheme: {{light: {{"cal-brand": "#BF6118", "cal-bg": "#F2F4F3", "cal-bg-default": "#F2F4F3"}}, dark: {{"cal-brand": "#EC9550", "cal-brand-text": "#1A0F06", "cal-bg": "#0F191C", "cal-bg-default": "#0F191C"}}}}}});
  }}
  liste.addEventListener("click", function (e) {{
    var b = e.target.closest("button"); if (!b) return;
    b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") === "true" ? "false" : "true");
    clearTimeout(attente); attente = setTimeout(afficher, 700);
  }});
  afficher();
  setTimeout(function () {{ if (!boite.querySelector("iframe")) document.getElementById("cal-souci").hidden = false; }}, 8000);
  document.addEventListener("DOMContentLoaded", function () {{ lienSecours(choisies()); }});
}})();
</script>
<p class="muted or" id="cal-souci" hidden>Le calendrier ne s'affiche pas ? <a id="cal-secours" href="{BOOK}" target="_blank" rel="noopener">Ouvre-le dans un nouvel onglet</a> (le lien ne mord pas).</p>
<p class="muted or">Tu préfères m'écrire deux lignes d'abord ? <a href="{LINKEDIN}" target="_blank" rel="noopener">Écris-moi sur LinkedIn</a>.</p>
</div></section>"""

MENTIONS = f"""<section><div class="wrap stack" style="gap:18px;max-width:760px">
<span class="eyebrow">Mentions légales</span><h1 class="t">Mentions légales et confidentialité</h1>
<h2 class="s">Éditeur du site</h2>
<p>Henri de Capèle, coach, à Montpellier. Pour me joindre : <a href="/contact">la page contact</a> ou <a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a>.</p>
<h2 class="s">Hébergeur</h2>
<p>Vercel Inc., 440 N Barranca Avenue #4133, Covina, CA 91723, États-Unis. vercel.com</p>
<h2 class="s">Tes données</h2>
<p>Ce site ne dépose pas de cookies lui-même. Il compte les visites avec Vercel Web Analytics, sans cookie et sans identifier personne : je vois seulement combien de personnes passent, et sur quelles pages. Il ne contient pas de formulaire : je ne recueille rien d'autre ici.</p>
<p>Le calendrier de la page contact est fourni par Cal.com, qui peut déposer ses propres cookies. Ce que tu y indiques (ton nom, ton e-mail) me sert uniquement à te répondre et à préparer notre échange.</p>
<h2 class="s">Images</h2>
<p>Les illustrations du site ont été créées avec l'aide d'une intelligence artificielle.</p>
<div class="cta"><a class="back" href="/">← Retour à l'accueil</a></div>
</div></section>"""

EXTRA_CSS = """
/* mise en ligne : polices servies par le site, liens à la place des boutons de la maquette */
@font-face{font-family:"Familjen Grotesk";src:url("/polices/FamiljenGrotesk-normal.woff2") format("woff2");font-weight:400 700;font-display:swap}
@font-face{font-family:"Public Sans";src:url("/polices/PublicSans-normal.woff2") format("woff2");font-weight:100 900;font-display:swap}
@font-face{font-family:"Public Sans";src:url("/polices/PublicSans-italic.woff2") format("woff2");font-weight:100 900;font-style:italic;font-display:swap}
html{-webkit-text-size-adjust:100%}
body{margin:0}
img{max-width:100%}
.sits a{display:block;text-decoration:none;font:italic 500 1.08rem/1.4 var(--body);color:var(--ink);background:var(--surface);border:1px solid var(--line);border-left:4px solid var(--ember);border-radius:12px;padding:16px 44px 16px 16px;position:relative}
.sits a::after{content:"\\2192";position:absolute;right:16px;top:50%;transform:translateY(-50%);font-style:normal;color:var(--ember)}
.sits a:hover,.more a:hover{border-color:var(--ember)}
.sits p{margin:0;font:italic 500 1.08rem/1.4 var(--body);color:var(--ink);background:var(--surface);border:1px solid var(--line);border-left:4px solid var(--ember);border-radius:12px;padding:16px}
a.back{display:inline}
.top a.brand{text-decoration:none;color:var(--ink)}
h1.t{font-size:clamp(1.6rem,3.4vw,2.2rem);font-weight:600}
h2.s{font-size:1.2rem;font-weight:600;margin-top:8px}
.bloc h2{font-size:clamp(1.5rem,3.6vw,2.1rem);font-weight:700;letter-spacing:-.01em}
.eyebrow{line-height:1.5}
.cred .liens{font-size:.95rem;color:var(--muted)}
img.photoqui{display:block;width:100%;height:auto;border-radius:16px}
.cred img.mini{width:112px;min-width:112px;height:112px;border-radius:50%;object-fit:cover;display:block}
img.portrait{display:block;width:220px;height:220px;max-width:100%;border-radius:50%;object-fit:cover;border:0;background:none;padding:0;aspect-ratio:1}
.testi details{margin-top:8px;font-size:.92rem}
.testi summary{cursor:pointer;color:var(--muted);text-decoration:underline}
.testi details p{margin-top:8px;font-style:italic}
.bandeau{border:0;background:var(--band);color:var(--band-ink);min-height:0;padding:clamp(28px,6vw,48px)}
.bandeau .bs{color:var(--band-muted)}
footer a{color:inherit}
.resa{background:var(--bg);border:1px solid var(--line);border-radius:16px;overflow:hidden}
.resa{min-height:520px}
.resa iframe{display:block;width:100%;border:0}
@media (max-width:700px){.resa{margin-inline:-8px}}
.offert{margin:0;font-weight:700;font-size:1.15rem;color:var(--ember)}
.sits.raisons button{padding:14px 44px 14px 16px}
.sits.raisons button::after{content:"";width:20px;height:20px;border:2px solid var(--line);border-radius:6px;box-sizing:border-box}
.sits.raisons button[aria-pressed="true"]{border-color:var(--ember);background:color-mix(in srgb,var(--ember) 12%,var(--surface))}
.sits.raisons button[aria-pressed="true"]::after{content:"\\2713";border-color:var(--ember);background:var(--ember);color:#fff;font:700 14px/16px var(--body);text-align:center}
.sitq{margin:0;font:italic 500 1.08rem/1.4 var(--body);color:var(--ink);background:var(--surface);border:1px solid var(--line);border-left:4px solid var(--ember);border-radius:12px;padding:16px}
"""

ERREUR = """<section><div class="wrap stack" style="gap:20px;max-width:760px">
<span class="eyebrow">Page introuvable</span>
<h1 class="t">Cette page n'existe pas, ou n'existe plus.</h1>
<p>Ce n'est pas grave. Le reste du site est là.</p>
<div class="cta"><a class="btn" href="/contact">On en parle ? · 30 min</a><a class="back" href="/">← Retour à l'accueil</a></div>
</div></section>"""

def linkify(s):
    """Les boutons de navigation de la maquette deviennent de vrais liens."""
    def rep(m):
        before, key, after, inner = m.group(1), m.group(2), m.group(3), m.group(4)
        attrs = (before + after).replace(' type="button"', "")
        attrs = attrs.replace(' style="text-decoration:none;color:var(--ink)"', "")
        return f'<a{attrs} href="{URL[key]}">{inner}</a>'
    return re.sub(r'<button([^>]*?) data-go="(\w+)"([^>]*)>(.*?)</button>', rep, s, flags=re.S)

def page(key, path, title, desc, content, script="", noindex=False):
    canon = BASE + (path if path != "/" else "/")
    e = lambda t: html.escape(t, quote=True)
    ld = ""
    if key == "accueil":
        ld = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"ProfessionalService",'
              '"name":"Henri de Capèle, coach de dirigeants et d\'entrepreneurs","url":"%s/","image":"%s/portrait.webp",'
              '"description":%s,"areaServed":["Montpellier","France"],'
              '"address":{"@type":"PostalAddress","addressLocality":"Montpellier","addressCountry":"FR"},'
              '"founder":{"@type":"Person","name":"Henri de Capèle","jobTitle":"Coach","sameAs":["%s"]}}</script>\n'
              % (BASE, BASE, '"' + desc.replace('"', '\\"') + '"', LINKEDIN))
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Henri de Capèle, coach">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE}/img/partage.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Une rivière dans la brume. Tu te sens fatigué. Tu t'ennuies. Henri de Capèle, entrepreneur et coach.">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/portrait.webp">
<link rel="preload" href="/polices/PublicSans-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/site.css">
{ld}<script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
<header class="top"><div class="wrap"><a class="back brand" href="/">Henri de Capèle</a><a class="btn" href="/contact">On en parle ? · 30 min</a></div></header>
<main>
{content}
</main>
<footer><div class="wrap"><span>Henri de Capèle · entrepreneur et coach, certifié Entreprenance Institut · À Montpellier et à distance</span><span><a href="/mentions-legales">Mentions légales</a> · <a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></span></div></footer>
{script}</body>
</html>
"""

def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)

def main():
    body = open(os.path.join(SRC, "maquette-corps.html"), encoding="utf-8").read()
    css = open(os.path.join(SRC, "maquette.css"), encoding="utf-8").read()
    write("css/site.css", css + EXTRA_CSS)

    views = dict(re.findall(r'<div class="view" id="v-(\w+)"(?: hidden)?>\n(.*?)\n?</div>(?=\n<div class="view"|\s*$)', body, flags=re.S))
    missing = set(PAGES) - set(views)
    assert not missing, missing

    matrice = open(os.path.join(SRC, "matrice.js"), encoding="utf-8").read()
    write("js/matrice.js", matrice)

    for key, (path, title, desc) in PAGES.items():
        c = views[key]
        if key == "contact":
            c = contact()
        c = linkify(c)
        assert "data-go" not in c, key
        if key == "accueil":
            c = re.sub(r'<span class="eyebrow">(Henri de Capèle, [^<]*)</span>', r'<h1 class="eyebrow">\1</h1>', c, count=1)
            c = c.replace('<h1>Tu te sens fatigué.</h1>', '<h2>Tu te sens fatigué.</h2>').replace("<h1>Tu t'ennuies.</h1>", "<h2>Tu t'ennuies.</h2>")
            c = c.replace('<div class="portrait mini"><b>Photo 1</b>Ton visage (jeudi)</div>',
                          '<img class="mini" src="/img/henri-accueil.webp" alt="Henri de Capèle, souriant" width="112" height="112">')
            c = re.sub(r'<span class="ph">.*?</span>', "", c, count=1, flags=re.S)
        else:
            # le premier titre de la page devient son titre principal
            c = re.sub(r"<h2>(.*?)</h2>", r'<h1 class="t">\1</h1>', c, count=1, flags=re.S)
        if key == "qui":
            c = c.replace('<div class="portrait" style="max-width:260px"><span><b>Photo 1</b><br>Ton visage (jeudi)</span></div>',
                          '<img class="portrait" src="/portrait.webp" alt="Portrait illustré d\'Henri de Capèle" width="220" height="220">')
            # témoignage dont la signature n'est pas confirmée : pas en ligne
            c = re.sub(r'<figure class="testi">(?:(?!</figure>).)*todo-in.*?</figure>\n?', "", c, flags=re.S)
        c = c.replace('src="img/', 'src="/img/')
        for forbidden in ("Photo 1", "Photo 2", "jeudi", "à confirmer", "Maquette", "todo"):
            assert forbidden not in c, (key, forbidden)
        script = '<script src="/js/matrice.js" defer></script>\n' if key == "outils" else ""
        out = "henri/index.html" if path == "/" else path.strip("/") + "/index.html"
        write(out, page(key, path, title, desc, c, script))

    write("mentions-legales/index.html", page("mentions", "/mentions-legales", "Mentions légales" + SUFFIX,
          "Mentions légales et confidentialité du site d'Henri de Capèle, coach à Montpellier.", MENTIONS, noindex=True))

    for r in RAISONS:
        write(f"contact/{r}/index.html", page("contact", "/contact", PAGES["contact"][1], PAGES["contact"][2], contact(r), noindex=True))

    write("404.html", page("erreur", "/404", "Page introuvable" + SUFFIX,
          "Cette page n'existe pas ou n'existe plus.", ERREUR, noindex=True))

    urls = [v[0] for v in PAGES.values()]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{BASE}{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    write("sitemap.xml", sm)
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    print("pages :", ", ".join(urls))

if __name__ == "__main__":
    main()
