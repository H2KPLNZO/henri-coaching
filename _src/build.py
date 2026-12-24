#!/usr/bin/env python3
"""Fabrique les pages du site à partir du design graphique (_src/graphique-corps.html + _src/graphique.css + _src/graphique-plus.css).
Les pages de situations (/ennui, /epuise…) viennent encore de _src/maquette-corps.html, rhabillées.
L'ancien générateur est gardé dans _src/build-ancien.py.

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
    "methode": ("/ma-methode", "Ma méthode : comment ça se passe, les outils, les tarifs" + SUFFIX,
        "Comment ça se passe avec moi : ton bilan, tes envies, tes engagements, tes outils. Quatre outils qu'on utilisera ensemble, une matrice de décision à essayer, et les tarifs."),
    "qui": ("/qui-je-suis", "Qui je suis" + SUFFIX,
        "Entrepreneur et coach d'entrepreneurs. Pendant 25 ans, ma passion, c'était l'innovation et les nouvelles technologies. Ma méthode : je pars de ton énergie. À Montpellier et à distance."),
    "conseil": ("/conseil", "Le conseil : industriel ou artisanal, prix ou volume, intégrer ou sous-traiter, vendre ou déléguer" + SUFFIX,
        "Les moments charnières de ta boîte. Il y a mille façons pertinentes de répondre à un même problème : explorer ces possibilités avec toi pour trouver celle qui te correspond."),
    "contact": ("/contact", "On en parle ? 30 minutes, offertes et sans engagement" + SUFFIX,
        "Choisis un créneau de 30 minutes, au téléphone ou en visio, pour parler de ce qui t'amène. Offert et sans engagement."),
}
URL = {k: v[0] for k, v in PAGES.items()}
# anciennes vues « comment » et « outils » : réunies dans la page « Ma méthode » (17/12)
URL["comment"] = "/ma-methode"
URL["outils"] = "/ma-methode#outils"


# identifiant de page dans graphique-corps.html -> clé de PAGES
GRAPHIQUE = {"accueil": "accueil", "qui-je-suis": "qui"}
SITUATIONS = ("gout", "heureux", "epuise", "oui", "autres")

def contact(raison=None, motifs=""):
    """Page de rendez-vous : les phrases à cocher (plusieurs possibles), puis le calendrier Cal.com
    qui reçoit le choix dans la question d'identifiant « raison »."""
    if raison:
        tete = '<div class="pagehead"><h1>Tu veux en parler ?</h1></div>'
        cases = "\n".join(
            f'<label><input type="checkbox" value="{html.escape(v, quote=True)}"{" checked" if k == raison else ""}>« {v} »</label>'
            for k, v in RAISONS.items())
        choix = f'<div class="choices" id="raisons">\n{cases}\n</div>\n<p>Tu peux en choisir plusieurs, ou aucune.</p>'
    else:
        tete = '<div class="pagehead"><span>Prendre rendez-vous</span><h1>Qu\'est-ce qui t\'amène ?</h1></div>'
        choix = '<div id="raisons" hidden></div>'
    return f"""<main class="inner">{motifs}{tete}
<section class="story"><b>Offert et sans engagement.</b>
<p>On en parle pendant 30 minutes, au téléphone ou en visio. Même si ta question est encore floue.</p>
{choix}
<div class="calendar" id="cal-rdv"></div>
<script>
(function (C, A, L) {{ let p = function (a, ar) {{ a.q.push(ar); }}; let d = C.document; C.Cal = C.Cal || function () {{ let cal = C.Cal; let ar = arguments; if (!cal.loaded) {{ cal.ns = {{}}; cal.q = cal.q || []; d.head.appendChild(d.createElement("script")).src = A; cal.loaded = true; }} if (ar[0] === L) {{ const api = function () {{ p(api, arguments); }}; const namespace = ar[1]; api.q = api.q || []; if (typeof namespace === "string") {{ cal.ns[namespace] = cal.ns[namespace] || api; p(cal.ns[namespace], ar); p(cal, ["initNamespace", namespace]); }} else p(cal, ar); return; }} p(cal, ar); }}; }})(window, "https://app.cal.com/embed/embed.js", "init");
Cal("init", "rdv", {{origin: "https://app.cal.com"}});
(function () {{
  var liste = document.getElementById("raisons"), boite = document.getElementById("cal-rdv"), attente;
  function choisies() {{
    return Array.prototype.map.call(liste.querySelectorAll("input:checked"), function (c) {{ return c.value; }});
  }}
  function lienSecours(c) {{
    var secours = document.getElementById("cal-secours");
    if (secours) secours.href = "{BOOK}" + (c.length ? "?" + c.map(function (x) {{ return "raison=" + encodeURIComponent(x); }}).join("&") : "");
  }}
  function afficher() {{
    var config = {{layout: "month_view", theme: "light"}}, c = choisies();
    if (c.length) config.raison = c;
    boite.innerHTML = "";
    lienSecours(c);
    Cal.ns.rdv("inline", {{elementOrSelector: "#cal-rdv", config: config, calLink: "{CAL}"}});
    Cal.ns.rdv("ui", {{theme: "light", hideEventTypeDetails: true, layout: "month_view", cssVarsPerTheme: {{light: {{"cal-brand": "#2949C7", "cal-brand-emphasis": "#1F3AA6", "cal-brand-text": "#FFFFFF", "cal-bg": "#FFFDF7", "cal-bg-default": "#FFFDF7", "cal-bg-emphasis": "#E8CDA5", "cal-bg-subtle": "#F1E2C8", "cal-bg-muted": "#F8F3E9", "cal-border": "#D8BC92", "cal-border-subtle": "#E8CDA5", "cal-border-emphasis": "#B95B43", "cal-border-booker": "#FFFDF7", "cal-text": "#242830", "cal-text-emphasis": "#242830", "cal-text-default": "#242830", "cal-text-subtle": "#6B5E4E", "cal-text-muted": "#9A8B76"}}, dark: {{"cal-brand": "#2949C7", "cal-brand-emphasis": "#1F3AA6", "cal-brand-text": "#FFFFFF", "cal-bg": "#FFFDF7", "cal-bg-default": "#FFFDF7", "cal-bg-emphasis": "#E8CDA5", "cal-bg-subtle": "#F1E2C8", "cal-bg-muted": "#F8F3E9", "cal-border": "#D8BC92", "cal-border-subtle": "#E8CDA5", "cal-border-emphasis": "#B95B43", "cal-border-booker": "#FFFDF7", "cal-text": "#242830", "cal-text-emphasis": "#242830", "cal-text-default": "#242830", "cal-text-subtle": "#6B5E4E", "cal-text-muted": "#9A8B76"}}}}}});
  }}
  liste.addEventListener("change", function () {{ clearTimeout(attente); attente = setTimeout(afficher, 700); }});
  afficher();
  setTimeout(function () {{ if (!boite.querySelector("iframe")) document.getElementById("cal-souci").hidden = false; }}, 8000);
  document.addEventListener("DOMContentLoaded", function () {{ lienSecours(choisies()); }});
}})();
</script>
<p id="cal-souci" hidden>Le calendrier ne s'affiche pas ? <a class="booking" id="cal-secours" href="{BOOK}" target="_blank" rel="noopener">Ouvre-le dans un nouvel onglet</a> (le lien ne mord pas).</p>
<p>Tu préfères m'écrire deux lignes d'abord ? <a href="{LINKEDIN}" target="_blank" rel="noopener">Écris-moi sur LinkedIn</a>.</p>
</section>
<section class="end"><a href="/">← Retour à l'accueil</a></section></main>"""

def conseil(motifs):
    """Page « Le conseil » : version 2 retravaillée avec Henri et GPT (23/12), mise en ligne à sa demande pour la voir en vrai."""
    return f"""<main class="inner conseil">{motifs}<div class="pagehead"><span>Le conseil</span><h1>Développement <em>industriel</em> ou <em>artisanal</em>&nbsp;?<br>Augmenter tes <em>prix</em> ou ton <em>volume</em>&nbsp;?<br><em>Intégrer</em> ou <em>sous&#8209;traiter</em>&nbsp;?<br><em>Vendre</em> ou <em>déléguer</em>&nbsp;?</h1></div>
<section class="story metier"><p class="metier-texte"><span>Il y a mille façons pertinentes de répondre à un même problème.</span><span>Explorer ces possibilités avec toi et trouver celle qui correspond le mieux à toi, à ta boîte, à tes clients et à tes collaborateurs.</span><em>Ça, c'est mon métier.</em></p>
<p>Depuis 25 ans en tant qu'entrepreneur, et depuis 10 ans en conseil aussi.</p>
<p class="charnieres">Ce que je préfère, ce sont les moments charnières de ta boîte <span>(et les tiens aussi, peut-être&nbsp;?)</span>.</p></section>
<section class="story sujets"><p>Augmenter tes prix et tes marges, élargir ton marché, structurer ta boîte pour la croissance, t'associer.</p><p>Réduire la voilure, sortir d'une situation intenable, faire face à un problème inattendu.</p></section>
<section class="story decisions"><h2>Trois exemples de mission</h2><div class="cas">
<article><h3>S'associer</h3><p class="parole">« On s'entend très bien, on partage les mêmes valeurs. Il nous faut juste un pacte. »</p><p>Tu veux t'associer&nbsp;? Je travaille avec toi et chacun de tes futurs associés pour confronter vos vraies attentes et bâtir un plan d'action concret qui vous rassemble.</p>
<details><summary>Concrètement&nbsp;?</summary><p class="etape"><b>D'abord, j'échange avec toi.</b><span>Tes objectifs, ta vision, tes envies, tes craintes.</span><span>Ce que tu souhaites mettre dans le projet&nbsp;: tes forces, tes compétences, ton argent, ton temps.</span><span>Et ce que tu attends de tes associés&nbsp;: ce qu'ils sont prêts à mettre selon toi, ou ce que tu aimerais qu'ils mettent.</span></p><p class="etape"><b>Ensuite, j'échange avec chacun d'entre eux,</b><span>avec les mêmes questions.</span></p><p class="etape"><b>Puis je vous réunis pour un atelier.</b><span>Chacun découvre ce que les autres ont répondu. « Ah non, pas du tout. »</span><span>Quand ça bloque, je le note. Je revois chacun seul, puis je vous réunis à nouveau.</span><span>Autant de fois qu'il le faut. En moyenne, ça prend deux tours, environ une semaine.</span></p><p class="etape"><b>Après, on se pose les questions concrètes.</b><span>Ce que chacun met&nbsp;: de l'argent, du temps, des compétences, un réseau.</span><span>Ce qu'il en attend en retour, et quand. Qui se paie, combien, à partir de quand.</span><span>Qui décide quoi.</span><span>Et si ça se passe très bien&nbsp;? Et si ça se passe mal&nbsp;?</span></p><p class="etape"><b>Enfin, on explore les comment.</b><span>Quelles sont les voies possibles, et celles qui vous rassemblent le plus&nbsp;?</span><span>Je détaille deux ou trois hypothèses plus structurées.</span><span>Vous choisissez votre préférée, et on la transforme en plan d'action opérationnel.</span></p></details>
<details><summary>Un cas réel</summary><div class="exemple"><p>Un jour, trois futurs associés m'ont contacté. Ils pensaient avoir juste besoin d'un peu d'expertise technique pour leur pacte.</p><p>Deux investissaient de l'argent, leur expérience et leur réseau. Le troisième avait très peu d'argent, il investissait son temps&nbsp;: c'est lui qui allait diriger l'entreprise.</p><p>Je les ai vus un par un, puis tous ensemble, plusieurs fois. Chacun a dit ce qu'il pensait apporter, ce qu'il attendait, ce qu'il craignait.</p><p>L'un avait peur de ne pas avoir accès aux bons interlocuteurs, dans un secteur très fermé.<br>Un autre, de confier son argent à quelqu'un qu'il connaissait peu.<br>Le troisième, de se retrouver dépossédé du projet.</p><p>Chacun aurait pu garder ça pour lui.</p><p class="res">À la fin, nous avons bâti leur plan d'action en prenant tout ça en compte.</p></div></details></article>
<article><h3>Réduire la voilure</h3><p class="parole">« J'ai monté ma boîte pour faire ce qui me plaît. Aujourd'hui, je me rends compte que je passe mes journées à la faire tourner. »</p><p>Tu passes tes journées à gérer, et tu as l'impression de bosser pour tes salariés&nbsp;? Je travaille avec toi pour revenir à ton métier, avec un plan d'action.</p>
<details><summary>Concrètement&nbsp;?</summary><p>Je regarde avec toi ce que tu veux garder de ton activité, et ce que tu veux réduire.</p><p>J'analyse avec toi tes recettes et tes charges, en temps, en argent et en satisfaction.</p><p>Pour chaque piste, je chiffre avec toi ce qu'elle te coûterait, ce qu'elle te rapporterait, et ce qu'elle changerait dans tes journées. Tu choisis.</p><p>Ensuite, j'établis avec toi le plan d'action concret, et je peux aussi t'accompagner dans sa réalisation.</p></details>
<details><summary>Un cas réel</summary><div class="exemple"><p>Un jour, un entrepreneur m'a contacté. Son métier ne lui plaisait plus.</p><p>Il avait l'impression de travailler toujours plus, pour faire toujours plus de chiffre d'affaires et payer ses salariés. Il était de moins en moins chez lui. Il courait tout le temps, sans jamais profiter de sa famille.</p><p>Ensemble, nous avons travaillé sur ses envies, ses forces, ses fragilités, et sur les ressources et les charges de son entreprise. Puis bâti un plan d'action pour réduire la voilure. Je l'ai accompagné à chaque étape.</p><p class="res">Un an après, il gagne plus et passe beaucoup plus de temps avec ses enfants. Et surtout, il a retrouvé la joie de son métier d'artisan.</p></div></details>
</article>
<article><h3>Sortir d'une situation intenable</h3><p>La situation est devenue intenable, pour toi et pour ton équipe&nbsp;? Je travaille avec toi sur un plan d'action pour en sortir.</p>
<details><summary>Concrètement&nbsp;?</summary><p>Je liste avec toi les liens à dénouer, et tu décides dans quel ordre. Le plan reste discret jusqu'au bon moment. Quand la pression monte, nous tenons bon.</p></details>
<details><summary>Un cas réel</summary><div class="exemple"><p>Un jour, une entrepreneure m'a contacté. Elle devait se séparer de son associé, qui était aussi mandataire de l'entreprise. La relation était devenue toxique, pour elle et pour ses collaborateurs.</p><p>Ensemble, nous avons listé tous les liens à dénouer, et elle a choisi l'ordre. Puis nous avons bâti un plan d'action, resté discret jusqu'au bon moment, en pensant d'abord à sa sécurité et à celle de son équipe.</p><p>Quand la pression est montée, jusqu'aux menaces, nous avons tenu bon.</p><p class="res">Ça a été long, ça a été dur, ça a été éprouvant. Mais aujourd'hui c'est fini, et elle se sent libérée.</p></div></details></article></div></section>
<section class="story temoins"><h2>Ce que mes clients en disent</h2><div class="temoin"><blockquote>« Sans ton soutien, ça aurait été beaucoup plus dur, plus long et avec plus de casse humaine et financière. »</blockquote><b>Sébastien, entrepreneur, auteur et conférencier</b></div><div class="temoin"><blockquote>« Il m'a aidée à diagnostiquer la situation, à acter des choix et à en assumer la responsabilité. »</blockquote><b>Laura G., fondatrice d'une école d'art</b><details><summary>Lire tout son message</summary><p>« Henri m'a accompagnée dans un moment que j'ai surnommé le « tsunami ». J'ai dû prendre une décision professionnelle et personnelle quasiment vitale mais qui s'est avérée très impactante pour moi sur les plans émotionnel, logistique, managérial, financier, juridique. Il a été d'une grande écoute et présent à tous moments du process de décision et d'action. Il m'a aidée à diagnostiquer la situation, à acter des choix (alors que ma carte mentale créait des dizaines de scenari) et à en assumer la responsabilité. Il m'a donné de la force, de la douceur aussi et m'a amenée à questionner mes moteurs d'action et mes différents biais. Son accompagnement a été une nécessité pendant cette phase de ma vie. »</p></details></div></section>
<section class="story comment"><h2>Comment je travaille</h2><p>Tu me racontes ce qui t'amène.</p><p>Si ça concerne tes associés ou ton équipe, je peux échanger avec eux aussi.</p><p>Quand je compare deux options avec toi, je regarde aussi ce qu'elles vont changer dans tes semaines et pour ton équipe.</p><p><b>Je fais avec toi un plan d'action. Si tu veux, je le mets en œuvre avec toi.</b></p><p class="casquettes">Je commence avec ma casquette de coach&nbsp;: les forces et les fragilités de chacun, ses envies, ses craintes. Je finis avec ma casquette de conseil&nbsp;: un projet structuré, avec un plan d'action précis. Les experts peuvent alors construire le montage juridique, financier et fiscal sur une base claire.</p></section>
<section class="end"><a class="cta" href="/contact">On en parle ? · 30 min</a><p class="tarif-conseil">Entreprises : 250 à 350 € HT de l'heure.<br>Freelances et indépendants : 150 à 210 € HT de l'heure.</p><a href="/">← Retour à l'accueil</a></section></main>"""

def erreur(motifs):
    return f"""<main class="inner">{motifs}<div class="pagehead"><span>Page introuvable</span><h1>Cette page n'existe pas, ou n'existe plus.</h1></div>
<section class="story"><p>Ce n'est pas grave. Le reste du site est là.</p></section>
<section class="end"><a class="cta" href="/contact">On en parle ? · 30 min</a>   <a href="/">← Retour à l'accueil</a></section></main>"""

def methode(corps):
    """« Ma méthode » : « Comment ça se passe » et « Les outils » réunis.
    Demande d'Henri (17/12) : une frise en trois temps, les 30 minutes, l'Entretien Entreprenance
    (ses cinq temps se déroulent au clic, mais restent dans la page pour Google), puis l'accompagnement
    avec ses étapes ; ensuite les outils, et les tarifs à la fin.
    Mots ajoutés : le libellé du « + » et l'étiquette « L'accompagnement » ; « Par quoi commencer »
    n'est pas affichée (trois étapes, en attente de sa réponse). Titre « Concrètement » retiré."""
    c, o = corps["comment-ca-se-passe"], corps["outils"]
    fin, etapes, concret, tarifs = '<section class="end">', '<ol class="chemin">', '<section class="story concret">', '<div class="pricing">'
    for x in (fin, etapes, concret, tarifs):
        assert c.count(x) == 1, x
    assert c.index(etapes) < c.index(concret) < c.index(tarifs) < c.index(fin) and o.count(fin) == 1
    tete = c[:c.index(etapes)]
    quatre = c[c.index(etapes):c.index(concret)]
    debut = c[c.index(concret):c.index(tarifs)]
    prix = c[c.index(tarifs):c.index(fin)]
    pied = c[c.index(fin):]
    a = '<div class="pagehead"><span>Le chemin</span>'
    assert tete.count(a) == 1
    tete = tete.replace(a, '<div class="pagehead"><span>Ma méthode</span>')
    # quatre étapes, titres en « ton / tes » : la troisième, « Par quoi commencer », devient « Tes engagements »
    # (proposition à valider par Henri) ; l'ancienne reste dans graphique-corps.html
    for a, b in (('<h3>Le bilan</h3>', '<h3>Ton bilan</h3>'),
                 ('<h3>Par quoi commencer</h3><p>On voit ensemble par quoi commencer.</p>',
                  '<h3>Tes engagements</h3><p>On regarde à quoi tu as dit oui, et la place que ça prend dans ton agenda.</p>')):
        assert quatre.count(a) == 1, a
        quatre = quatre.replace(a, b)
    m = re.search(r'<section class="story concret"><h2>Concrètement</h2>\s*(<div class="temps">.*?</div>)\s*'
                  r'<div class="temps entretien">(<span class="chip">.*?</span><p>.*?</p>)\s*(<ol class="chemin durees">.*?</ol>)</div>\s*</section>\s*$',
                  debut, flags=re.S)
    assert m, "bloc « Concrètement » : structure inattendue"
    # la question d'Entreprenance (mots donnés par Henri), juste sous le titre de l'entretien
    ee = m.group(2)
    assert ee.count('</span><p>') == 1
    ee = ee.replace('</span><p>', '</span><p class="question-ee">Qui es-tu dans ce que tu fais ?</p><p>')
    frise = (f'<section class="story concret"><ol class="frise">\n<li>{m.group(1)}</li>\n'
             f'<li><div class="temps entretien">{ee}<details><summary>Voir les cinq temps de l\'entretien</summary>{m.group(3)}</details></div></li>\n'
             f'<li><div class="temps accomp"><span class="chip">L\'accompagnement</span>{quatre}</div></li>\n</ol></section>')
    o = o[:o.index(fin)]
    o = re.sub(r'^<main class="inner">', '', re.sub(r'<svg[^>]*class="motifs".*?</svg>', '', o, count=1, flags=re.S))
    t = re.search(r'<div class="pagehead"><span>(.*?)</span><h1>(.*?)</h1></div>', o)
    o = o.replace(t.group(0), f'<div class="pagehead"><span>{t.group(1)}</span><h2 class="titre">{t.group(2)}</h2></div>')
    for interdit in ("data:image", 'href="#', "atelier graphique", "vercel.live"):
        assert interdit not in c + o, interdit
    return f'{tete}{frise}<div id="outils">{o}</div>{prix}{pied}'

def situation(vue, motifs):
    """Une ancienne page de situation, rhabillée avec les classes du design graphique (textes inchangés)."""
    m = re.search(r'<span class="eyebrow">(.*?)</span><h2>(.*?)</h2>\n(.*?)\n<div class="cta">', vue, flags=re.S)
    phrase, titre, corps = m.group(1), m.group(2), m.group(3)
    corps = re.sub(r'<button class="back" type="button" data-go="(\w+)">(.*?)</button>',
                   lambda g: f'<a href="{URL[g.group(1)]}">{g.group(2)}</a>', corps)
    corps = corps.replace('src="img/', 'src="/img/')
    assert "data-go" not in corps and "<button" not in corps
    return f"""<main class="inner situation">{motifs}<div class="pagehead"><h1>{titre}</h1></div>
<section class="story"><p class="phrase">{phrase}</p>
{corps}
</section>
<section class="end"><a class="cta" href="/contact">On en parle ? · 30 min</a>   <a href="/">← Retour à l'accueil</a></section></main>"""

# image de partage propre à une page (cartes de la Sélection LinkedIn, 18/12) ; sinon la rivière
PARTAGE = {
    "qui": ("/img/partage-qui-je-suis-2.jpg", "Tout va bien. Et pourtant, je ne suis pas heureux. Qui je suis, Henri de Capèle."),
    "methode": ("/img/partage-ma-methode-2.jpg", "Je suis crevé. Même le Berocca ne marche plus. Ma méthode, Henri de Capèle."),
    "contact": ("/img/partage-contact.jpg", "On en parle ? 30 minutes, offertes et sans engagement. Prendre rendez-vous, Henri de Capèle."),
    "outils": ("/img/partage-outils-2.jpg", "J'ai plus envie. C'est grave, docteur ? Mes outils, Henri de Capèle."),
}
PARTAGE_DEFAUT = ("/img/partage.jpg", "Une rivière dans la brume. Tu te sens fatigué. Tu t'ennuies. Henri de Capèle, entrepreneur et coach.")

def page(key, path, title, desc, content, script="", noindex=False, ident=None, partage=None, canon_path=None):
    canon = BASE + (canon_path or path)
    og_url = BASE + path
    img, img_alt = PARTAGE.get(partage or key, PARTAGE_DEFAUT)
    e = lambda t: html.escape(t, quote=True)
    ld = ""
    if key == "accueil":
        ld = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"ProfessionalService",'
              '"name":"Henri de Capèle, coach de dirigeants et d\'entrepreneurs","url":"%s/","image":"%s/img/henri-portrait.jpg",'
              '"description":%s,"areaServed":["Montpellier","France"],'
              '"address":{"@type":"PostalAddress","addressLocality":"Montpellier","addressCountry":"FR"},'
              '"founder":{"@type":"Person","name":"Henri de Capèle","jobTitle":"Coach","sameAs":["%s"]}}</script>\n'
              % (BASE, BASE, '"' + desc.replace('"', '\\"') + '"', LINKEDIN))
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    # l'accueil n'a pas d'en-tête (choix d'Henri) ; les autres pages gardent le nom et le bouton
    # plus de bandeau (nom + bouton) en haut des pages, décision d'Henri du 17/12 ; un simple retour à l'accueil
    entete = "" if key == "accueil" else '<nav class="retour"><a href="/">← Accueil</a></nav>\n'
    preload = '<link rel="preload" as="image" href="/img/henri-qui-je-suis.webp" fetchpriority="high">\n' if key == "accueil" else ""
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Henri de Capèle, coach">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{og_url}">
<meta property="og:image" content="{BASE}{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(img_alt)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/img/favicon.png">
<link rel="apple-touch-icon" href="/img/icone-180.png">
{preload}<link rel="stylesheet" href="/css/site.css">
{ld}<script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
{entete}<div id="{ident or key}">
{content}
</div>
<footer><span>Henri de Capèle · entrepreneur et coach, certifié Entreprenance Institut</span><span><a href="/mentions-legales">Mentions légales</a>{"" if (ident or key) == "accueil" else f' · <a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a>'}</span></footer>
{script}</body>
</html>
"""

def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)

def lire(nom):
    return open(os.path.join(SRC, nom), encoding="utf-8").read()

def main():
    write("css/site.css", lire("graphique.css") + lire("graphique-plus.css"))
    write("js/matrice.js", lire("matrice.js"))

    corps = dict(re.findall(r'<!-- page:([\w-]+) -->\n(.*?)\n(?=\n<!-- page:|$)', lire("graphique-corps.html"), flags=re.S))
    assert set(GRAPHIQUE) | {"mentions-legales", "comment-ca-se-passe", "outils"} == set(corps), set(corps)
    motifs = re.search(r'<svg[^>]*class="motifs".*?</svg>', corps["mentions-legales"], flags=re.S).group(0)
    anciennes = dict(re.findall(r'<div class="view" id="v-(\w+)"(?: hidden)?>\n(.*?)\n?</div>(?=\n<div class="view"|\s*$)', lire("maquette-corps.html"), flags=re.S))

    for ident, key in GRAPHIQUE.items():
        path, title, desc = PAGES[key]
        c = corps[ident]
        for interdit in ("data:image", 'href="#', "atelier graphique", "vercel.live"):
            assert interdit not in c, (ident, interdit)
        script = ""
        out = "henri/index.html" if path == "/" else path.strip("/") + "/index.html"
        write(out, page(key, path, title, desc, c, script, ident=ident))

    path, title, desc = PAGES["methode"]
    write("ma-methode/index.html", page("methode", path, title, desc, methode(corps),
          '<script src="/js/matrice.js" defer></script>\n', ident="ma-methode"))
    # /outils : la même page, ouverte sur les outils, avec son image de partage (carte LinkedIn « Mes outils »)
    write("outils/index.html", page("methode", "/outils", "Mes outils : l'énergie, la réserve, la boussole, la balance" + SUFFIX,
          "Quatre outils qu'on utilisera ensemble, et une matrice de décision à essayer sur une activité de ta semaine.", methode(corps),
          '<script src="/js/matrice.js" defer></script>\n<script>if(!location.hash)location.replace("#outils")</script>\n',
          ident="ma-methode", partage="outils", canon_path="/ma-methode"))

    for key in SITUATIONS:
        path, title, desc = PAGES[key]
        write(path.strip("/") + "/index.html", page(key, path, title, desc, situation(anciennes[key], motifs), ident="situation"))

    path, title, desc = PAGES["conseil"]
    write("conseil/index.html", page("conseil", path, title, desc, conseil(motifs)))

    path, title, desc = PAGES["contact"]
    write("contact/index.html", page("contact", path, title, desc, contact(None, motifs)))
    for r in RAISONS:
        write(f"contact/{r}/index.html", page("contact", "/contact", title, desc, contact(r, motifs), noindex=True))

    write("mentions-legales/index.html", page("mentions", "/mentions-legales", "Mentions légales" + SUFFIX,
          "Mentions légales et confidentialité du site d'Henri de Capèle, coach à Montpellier.", corps["mentions-legales"], noindex=True, ident="mentions-legales"))
    write("404.html", page("erreur", "/404", "Page introuvable" + SUFFIX,
          "Cette page n'existe pas ou n'existe plus.", erreur(motifs), noindex=True))

    urls = [v[0] for v in PAGES.values()]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{BASE}{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    write("sitemap.xml", sm)
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    print("pages :", ", ".join(urls))

if __name__ == "__main__":
    main()
