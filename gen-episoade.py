#!/usr/bin/env python3
"""
Generator pagini statice pentru Note din Cabinet.
Citeste note-din-cabinet.json si produce:
  1. cate o pagina statica COMPLETA /nc/{episod}.html cu tot textul episodului in HTML
     (vizibil pentru Google si crawlerele AI, OG tags corecte pentru social)
  2. sitemap.xml actualizat (pagini + articole + episoade)

FLUX LA UN EPISOD NOU:
  1. adaugi episodul in note-din-cabinet.json (cu publicat:true)
  2. rulezi: python3 gen-episoade.py
  3. git add -A && commit && push

EPISOD IN AVANS (doar pentru abonatii newsletterului):
  pune "vizibil_de_la": "AAAA-LL-ZZ" in episod. Pana la data aia pagina exista la
  link direct (cu noindex), dar NU apare in lista, in sitemap si nici in butonul
  "Episodul urmator" al episodului anterior. In ziua respectiva doar rulezi din nou
  scriptul + commit + push, si episodul devine public.

LINK DE FOLOSIT IN RECLAME: https://edivlaston.ro/note-din-cabinet/6
(serveste direct pagina statica a episodului, cu tot textul)
"""
import json, re, os, datetime, html

BASE = "https://edivlaston.ro"
IMG  = f"{BASE}/edi-vlaston.webp"
TODAY = datetime.date.today().isoformat()
OUTDIR = "nc"

LUNI = {1:"ianuarie",2:"februarie",3:"martie",4:"aprilie",5:"mai",6:"iunie",
        7:"iulie",8:"august",9:"septembrie",10:"octombrie",11:"noiembrie",12:"decembrie"}
def data_ro(iso):
    try:
        d = datetime.date.fromisoformat(iso)
        return f"{d.day} {LUNI[d.month]} {d.year}"
    except: return iso

def text_din_continut(continut, n=155):
    t = re.sub(r"<[^>]+>", " ", continut)
    t = re.sub(r"\s+", " ", t).strip()
    return (t[:n].rsplit(" ", 1)[0] + "…") if len(t) > n else t

eps = json.load(open("note-din-cabinet.json", encoding="utf-8"))
eps = [e for e in eps if e.get("publicat") is not False]
eps.sort(key=lambda e: e["episod"])
# episoadele "in avans" (vizibil_de_la in viitor) exista doar la link direct
vizibile = [e for e in eps if e.get("vizibil_de_la", "") <= TODAY]

os.makedirs(OUTDIR, exist_ok=True)
for f in os.listdir(OUTDIR):
    if f.endswith(".html"):
        os.remove(os.path.join(OUTDIR, f))

NAV = '''<nav id="nav">
  <a href="/" class="nav-brand">Edi Vlaston<span>.</span></a>
  <div class="nav-links">
    <a href="/barbati">Pentru Ei</a>
    <a href="/femei">Pentru Ele</a>
    <a href="/terapie-cuplu">Terapie de cuplu</a>
    <!-- MENIU-SITUATII -->
    <div class="nav-drop">
      <button type="button" class="nav-drop-btn">Cu ce vin oamenii</button>
      <div class="nav-drop-list">
        <a href="/depresie">Depresie</a>
        <a href="/anxietate">Anxietate</a>
        <a href="/atacuri-de-panica">Atacuri de panică</a>
        <a href="/burnout">Burnout</a>
        <a href="/#cu-ce-vin">Toate situațiile</a>
      </div>
    </div>
    <!-- /MENIU-SITUATII -->
    <a href="/despre">Despre</a>
    <a href="/blog">Blog</a>
    <a href="/note-din-cabinet" class="active">Note din Cabinet</a>
    <a href="/intrebari-frecvente">Întrebări</a>
    <a href="/preturi">Prețuri</a>
    <a href="/contact">Contact</a>
    <a href="/en" class="nav-lang" hreflang="en" lang="en" title="English">EN</a>
    <button type="button" onclick="openCal()" class="nav-cta" data-cal>Rezervă o primă ședință</button>
  </div>
  <a href="/en" class="nav-lang-m" hreflang="en" lang="en" title="English" aria-label="English version">EN</a>
  <button class="hamburger" id="hamburger" onclick="toggleMenu()" aria-label="Meniu">
    <span></span><span></span><span></span>
  </button>
</nav>
<div class="mobile-menu" id="mobile-menu">
  <a href="/barbati" onclick="closeMenu()">Pentru Ei</a>
  <a href="/femei" onclick="closeMenu()">Pentru Ele</a>
  <a href="/terapie-cuplu" onclick="closeMenu()">Terapie de cuplu</a>
  <!-- MENIU-SITUATII-M -->
  <details class="mob-drop">
    <summary>Cu ce vin oamenii</summary>
      <a href="/depresie" onclick="closeMenu()">Depresie</a>
      <a href="/anxietate" onclick="closeMenu()">Anxietate</a>
      <a href="/atacuri-de-panica" onclick="closeMenu()">Atacuri de panică</a>
      <a href="/burnout" onclick="closeMenu()">Burnout</a>
      <a href="/#cu-ce-vin" onclick="closeMenu()">Toate situațiile</a>
  </details>
  <!-- /MENIU-SITUATII-M -->
  <a href="/despre" onclick="closeMenu()">Despre</a>
  <a href="/blog" onclick="closeMenu()">Blog</a>
  <a href="/note-din-cabinet" onclick="closeMenu()">Note din Cabinet</a>
  <a href="/intrebari-frecvente" onclick="closeMenu()">Întrebări Frecvente</a>
  <a href="/preturi" onclick="closeMenu()">Prețuri</a>
  <a href="/contact" onclick="closeMenu()">Contact</a>
  <a href="/en" hreflang="en" lang="en" onclick="closeMenu()">English</a>
  <a href="tel:+40744370179" class="mobile-phone" onclick="closeMenu()">📞 0744 370 179</a>
  <button type="button" onclick="openCal(); closeMenu();" class="mobile-cta" data-cal>Rezervă o primă ședință</button>
</div>'''

FOOTER = '''<!-- Bara de contact -->
<div style="text-align:center;padding:30px 20px;border-top:1px solid var(--stone);background:var(--sand)">
  <p style="font-size:.7rem;font-weight:500;letter-spacing:.16em;text-transform:uppercase;color:var(--muted);margin-bottom:14px">Sună sau scrie direct</p>
  <div style="display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:10px 16px;font-size:.92rem">
    <a href="tel:+40744370179" style="color:var(--terra);font-weight:500;text-decoration:none">0744 370 179</a>
    <span style="color:var(--stone)" aria-hidden="true">·</span>
    <a href="https://wa.me/40744370179" target="_blank" rel="noopener" style="color:var(--terra);font-weight:500;text-decoration:none">WhatsApp</a>
    <span style="color:var(--stone)" aria-hidden="true">·</span>
    <a href="https://t.me/edivlaston" target="_blank" rel="noopener" style="color:var(--terra);font-weight:500;text-decoration:none">Telegram</a>
    <span style="color:var(--stone)" aria-hidden="true">·</span>
    <a href="mailto:office@edivlaston.ro" style="color:var(--terra);font-weight:500;text-decoration:none">office@edivlaston.ro</a>
  </div>
</div>
<footer>
  <div class="container">
    <div class="footer-in">
      <div class="footer-brand">Edi Vlaston<span>.</span></div>
        <a href="mailto:office@edivlaston.ro">office@edivlaston.ro</a></div>
      <a href="/confidentialitate" style="display:block;text-align:center;font-size:.78rem;color:var(--muted);margin:8px 0;">Politica de confidențialitate</a>
      <a href="/en" hreflang="en" lang="en" style="display:block;text-align:center;font-size:.78rem;color:var(--muted);margin:8px 0;">English</a>
      <span class="footer-copy">© 2026 Cabinet Individual de Psihologie · Cod 22334</span>
    </div>
  </div>
</footer>
<!-- Calendly Event Tracking -->
<script>
window.addEventListener('message', function(e) {
  if (e.data.event && e.data.event.indexOf('calendly') === 0) {
    if (typeof gtag === 'function' && e.data.event === 'calendly.event_type_viewed') { gtag('event', 'calendly_calendar_vazut', {'pagina': location.pathname}); }
    if (typeof gtag === 'function' && e.data.event === 'calendly.date_and_time_selected') { gtag('event', 'calendly_ora_aleasa', {'pagina': location.pathname}); }
    if (e.data.event === 'calendly.event_scheduled') {
      if (typeof gtag === 'function') {
        gtag('event', 'programare_calendly', {
          'event_category': 'conversie',
          'event_label': 'Calendly Programare Finalizata'
        });
        gtag('event', 'conversion', {
          'send_to': 'AW-17654719970/VtMcCPnxyc8cEOLLtuJB'
        });
      }
      if (typeof fbq === 'function') {
        fbq('track', 'Schedule', {content_name: 'Programare_Finalizata'});
      }
    }
  }
});
</script>
<!-- End Calendly Event Tracking -->
<script>
/* Click WhatsApp / telefon / telegram / email -> GA4 + Meta */
document.addEventListener('click', function (e) {
  var a = e.target;
  while (a && a.tagName !== 'A') a = a.parentElement;
  if (!a || !a.href) return;
  var h = a.href, canal = null;
  if (h.indexOf('wa.me') !== -1 || h.indexOf('api.whatsapp.com') !== -1) canal = 'whatsapp';
  else if (h.indexOf('tel:') === 0) canal = 'telefon';
  else if (h.indexOf('t.me/') !== -1) canal = 'telegram';
  else if (h.indexOf('mailto:') === 0) canal = 'email';
  if (!canal) return;
  if (typeof gtag === 'function') {
    gtag('event', 'contact_' + canal, {'event_category': 'contact', 'event_label': canal});
  }
  if (typeof fbq === 'function') fbq('track', 'Contact', {content_name: canal});
}, true);
</script>'''

PAGE = '''<!DOCTYPE html>
<html lang="ro">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <link rel="canonical" href="{base}/note-din-cabinet/{ep}">
  <meta name="description" content="{desc}">{robots}
  <title>{title}</title>
  <meta property="og:type" content="article">
  <meta property="og:title" content="{ogtitle}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{base}/note-din-cabinet/{ep}">
  <meta property="og:image" content="{img}">
  <meta name="twitter:card" content="summary_large_image">
  <script async src="https://www.googletagmanager.com/gtag/js?id=AW-17654719970"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', 'G-2W226C545N');
    gtag('config', 'AW-17654719970');
  </script>
  <meta name="google-site-verification" content="z14BQ7ieyIuxJ1hAWddXO5ljOwfq92d7fcFSMoB_gn0">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400;1,500&family=Jost:wght@300;400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/style.css?v=64">
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": {schema_titlu},
    "description": {schema_desc},
    "datePublished": "{data}",
    "image": "{img}",
    "author": {{"@type": "Person", "name": "Edi Vlaston", "jobTitle": "Psihoterapeut", "url": "{base}/despre"}},
    "publisher": {{
      "@type": "Organization",
      "name": "Edi Vlaston · Cabinet Individual de Psihologie",
      "logo": {{"@type": "ImageObject", "url": "{img}"}}
    }},
    "mainEntityOfPage": {{"@type": "WebPage", "@id": "{base}/note-din-cabinet/{ep}"}},
    "isPartOf": {{"@type": "CreativeWorkSeries", "name": "Note din Cabinet"}}
  }}
  </script>
  <style>
    .nc-wrap{{max-width:720px;margin:0 auto;padding:0 24px}}
    .nc-header{{padding:120px 0 0;text-align:center}}
    .nc-cat{{font-size:.7rem;font-weight:500;letter-spacing:.14em;text-transform:uppercase;color:var(--terra);margin-bottom:16px}}
    .nc-header h1{{font-family:var(--serif);font-size:clamp(1.7rem,3.6vw,2.6rem);font-weight:400;line-height:1.22;color:var(--ink);margin-bottom:12px}}
    .nc-episub{{font-size:.95rem;color:var(--muted);margin-bottom:14px;letter-spacing:.02em}}
    .nc-date{{font-size:.82rem;color:var(--light)}}
    .nc-body{{padding:44px 0;font-family:var(--serif);font-size:1.18rem;color:var(--ink);line-height:1.85;font-weight:400}}
    .nc-body p{{margin-bottom:16px}}
    .nc-body .ep-inner{{color:var(--warm);font-style:italic;padding-left:18px;border-left:2px solid var(--sand);margin:16px 0}}
    .nc-body em{{font-style:italic;color:var(--warm)}}
    .nc-body .ep-sep{{border:none;border-top:1px solid var(--stone);width:60px;margin:26px auto;opacity:.7}}
    .nc-body .ep-disclaimer{{font-size:.92rem;color:var(--muted);font-style:italic;line-height:1.7;margin-top:8px}}
    .nc-body .ep-punte{{font-size:.95rem;line-height:1.7;margin-top:26px;padding-top:18px;border-top:1px solid var(--stone);color:var(--warm)}}
    .nc-body .ep-punte a{{color:var(--terra);text-decoration:none;border-bottom:1px solid rgba(198,122,84,.35)}}
    .nc-body .ep-punte a:hover{{border-bottom-color:var(--terra)}}
    .nc-help{{margin:36px 0 4px;padding:22px 24px;background:var(--sand);border-left:3px solid var(--terra);border-radius:8px}}
    .nc-help .lbl{{font-size:.72rem;font-weight:500;letter-spacing:.14em;text-transform:uppercase;color:var(--terra);margin-bottom:10px}}
    .nc-help p{{font-size:.9rem;color:var(--warm);line-height:1.7;margin-bottom:10px}}
    .nc-help p:last-child{{margin-bottom:0}}
    .nc-help a{{color:var(--bark);font-weight:500;text-decoration:none;border-bottom:1px solid var(--stone)}}
    .nc-sub{{margin:40px 0;padding:28px;background:var(--sand);border-radius:8px}}
    .nc-sub .lbl{{font-size:.72rem;font-weight:500;letter-spacing:.14em;text-transform:uppercase;color:var(--terra);margin-bottom:8px}}
    .nc-sub p{{font-size:.92rem;color:var(--warm);line-height:1.7;margin-bottom:18px}}
    .nc-nav{{display:flex;justify-content:space-between;gap:12px;padding:28px 0;border-top:1px solid var(--stone)}}
    .nc-nav a{{font-size:.82rem;color:var(--terra);text-decoration:none;letter-spacing:.03em;padding:9px 18px;border:1px solid var(--stone);border-radius:30px;transition:border-color .2s}}
    .nc-nav a:hover{{border-color:var(--bark)}}
    .nc-nav a.disabled{{opacity:.3;pointer-events:none}}
    .nc-back{{display:inline-block;margin:20px 0;font-size:.82rem;color:var(--terra);text-decoration:none}}
    @media(max-width:680px){{.nc-header{{padding:90px 0 0}}.nc-wrap{{padding:0 20px}}}}
  </style>
<script>
function toggleMenu(){{var m=document.getElementById('mobile-menu'),b=document.getElementById('hamburger');if(!m||!b)return;b.classList.toggle('open');m.classList.toggle('open');document.body.style.overflow=m.classList.contains('open')?'hidden':'';}}
function closeMenu(){{var m=document.getElementById('mobile-menu'),b=document.getElementById('hamburger');if(m)m.classList.remove('open');if(b)b.classList.remove('open');document.body.style.overflow='';}}
</script>
<script>/* sursa vizitei -> campurile ascunse din formularul contact */(function(){{var K='edi_sursa';try{{var ss=window.sessionStorage;if(!ss.getItem(K)){{var q=new URLSearchParams(location.search),v;if(q.get('gclid'))v='google-ads gclid';else if(q.get('gbraid'))v='google-ads gbraid';else if(q.get('wbraid'))v='google-ads wbraid';else if(q.get('utm_source')||q.get('utm_medium')||q.get('utm_campaign'))v='utm: '+[q.get('utm_source')||'-',q.get('utm_medium')||'-',q.get('utm_campaign')||'-'].join(' / ');else v=document.referrer||'direct';ss.setItem(K,String(v).slice(0,300));}}}}catch(e){{}}document.addEventListener('submit',function(e){{try{{var f=e.target;if(!f||f.getAttribute('name')!=='contact')return;var s=f.querySelector('input[name=sursa]'),p=f.querySelector('input[name=pagina]');if(p)p.value=location.pathname;if(s)s.value=window.sessionStorage.getItem(K)||'';}}catch(e){{}}}},true);}})();</script>
</head>
<body>
{nav}

<article class="nc-wrap">
  <div class="nc-header">
    <div class="nc-cat">Note din Cabinet · {personaj}</div>
    <h1>{titlu}</h1>
    <div class="nc-episub">{subtitlu}</div>
    <div class="nc-date">{data_ro}</div>
  </div>

  <div class="nc-body">
{continut}
  </div>
{help_box}
  <div class="nc-sub">
    <div class="lbl">Episoade în avans</div>
    <p>Primește fiecare episod nou cu 2-3 zile înainte de publicare.</p>
    <div id="form-modal-wrap">
      <div style="display:flex;gap:10px;flex-wrap:wrap">
        <input type="text" id="modal-nume" placeholder="Prenumele tău" style="flex:1;min-width:140px;padding:11px 14px;border:1px solid var(--stone);background:var(--white);color:var(--ink);font-family:var(--sans);font-size:.9rem;border-radius:4px;outline:none">
        <input type="email" id="modal-email" placeholder="Adresa de email" style="flex:2;min-width:180px;padding:11px 14px;border:1px solid var(--stone);background:var(--white);color:var(--ink);font-family:var(--sans);font-size:.9rem;border-radius:4px;outline:none">
        <button onclick="trimiteAbonare()" style="padding:11px 20px;background:var(--terra);color:var(--white);border:none;font-family:var(--sans);font-size:.9rem;font-weight:500;border-radius:4px;cursor:pointer;white-space:nowrap">Abonează-mă</button>
      </div>
      <p style="font-size:.75rem;color:var(--muted);margin-top:10px">Fără spam. Te dezabonezi oricând.</p>
    </div>
    <div id="form-modal-confirmare" style="display:none">
      <p style="font-size:.92rem;color:var(--ink);line-height:1.7">Bine ai venit în listă. Următorul episod ajunge direct la tine.</p>
    </div>
  </div>

  <div class="nc-nav">
    {prev_link}
    {next_link}
  </div>

  <a href="/note-din-cabinet" class="nc-back">← Toate episoadele</a>
</article>

<link href="https://assets.calendly.com/assets/external/widget.css" rel="stylesheet">
<script>
(function(){{
  var U='https://calendly.com/eduard-vlaston-eiv3',loading=false,ready=false,pending=false;
  function inject(){{
    if(ready||loading)return; loading=true;
    var s=document.createElement('script');
    s.src='https://assets.calendly.com/assets/external/widget.js';
    s.onload=function(){{ready=true; if(pending){{pending=false; Calendly.initPopupWidget({{url:U}});}}}};
    document.body.appendChild(s);
  }}
  window.openCal=function(){{if(typeof gtag==='function'){{gtag('event','calendly_deschis',{{pagina:location.pathname}});}}
    if(ready&&window.Calendly){{Calendly.initPopupWidget({{url:U}});}}
    else{{pending=true; inject();}}
    return false;
  }};
  ['pointerdown','touchstart','keydown','scroll'].forEach(function(e){{
    window.addEventListener(e,inject,{{once:true,passive:true}});
  }});
}})();
</script>

{footer}
<script>
function trimiteAbonare() {{
  var nume = document.getElementById('modal-nume').value.trim();
  var email = document.getElementById('modal-email').value.trim();
  if (!email) {{ alert('Te rog completează adresa de email.'); return; }}
  var btn = document.querySelector('#form-modal-wrap button');
  btn.textContent = 'Se trimite...'; btn.disabled = true;
  var date = {{ nume: nume, email: email, pagina: '/note-din-cabinet/{ep}' }};
  function _confirmaAbonare() {{
    document.getElementById('form-modal-wrap').style.display = 'none';
    document.getElementById('form-modal-confirmare').style.display = 'block';
    if (typeof gtag === 'function') gtag('event', 'abonare_lista', {{'event_category': 'lead'}});
    if (typeof fbq === 'function') fbq('track', 'Lead', {{content_name: 'Abonare_Note_Cabinet'}});
  }}
  fetch('https://script.google.com/macros/s/AKfycbx25PVLvMgUgVACP2ReYX4XX8TP5gq_YbLWCQTvjt98bpR41Q5oORgoEChGgjkePNnKIA/exec?' + new URLSearchParams(date).toString(), {{
    method: 'POST',
    mode: 'no-cors',
    headers: {{ 'Content-Type': 'text/plain;charset=utf-8' }},
    body: JSON.stringify(date)
  }}).then(_confirmaAbonare).catch(_confirmaAbonare);
}}
</script>
</body>
</html>
'''

HELP_BOX = '''
  <div class="nc-help">
    <div class="lbl">Dacă treci printr-un moment greu</div>
    <p>Dacă tu sau cineva apropiat vă simțiți copleșiți sau vă trec prin minte gânduri de a renunța, nu rămâneți singuri cu ele. Nu e un semn de slăbiciune să ceri ajutor — e primul pas.</p>
    <p><strong>Urgențe, pericol imediat:</strong> sună <a href="tel:112">112</a> (non-stop).<br>
    <strong>Telefonul Verde Antisuicid:</strong> <a href="tel:0800801200">0800 801 200</a> (apel gratuit).</p>
    <p>Și, dacă vrei să lucrăm împreună, îți stau alături în cabinet.</p>
  </div>
'''

for e in eps:
    ep = e["episod"]
    ascuns = e not in vizibile
    # un episod vizibil navigheaza doar printre cele vizibile; unul ascuns, printre toate
    nav_eps = eps if ascuns else vizibile
    i = nav_eps.index(e)
    titlu = e["titlu"]
    personaj = e.get("personaj", "")
    subtitlu = e.get("subtitlu", "")
    data = e.get("data", TODAY)
    desc = e.get("hook") or subtitlu or text_din_continut(e["continut"])
    continut = e["continut"]

    full_title = f"{titlu} · Note din Cabinet"
    if len(full_title) > 60:
        full_title = f"{titlu[:42]}… · Note din Cabinet"

    prev_ep = nav_eps[i-1] if i > 0 else None
    next_ep = nav_eps[i+1] if i < len(nav_eps)-1 else None
    prev_link = (f'<a href="/note-din-cabinet/{prev_ep["episod"]}">← Episodul anterior</a>'
                 if prev_ep else '<a class="disabled">← Episodul anterior</a>')
    next_link = (f'<a href="/note-din-cabinet/{next_ep["episod"]}">Episodul următor →</a>'
                 if next_ep else '<a class="disabled">Episodul următor →</a>')

    page = PAGE.format(
        base=BASE, ep=ep, img=IMG,
        title=html.escape(full_title),
        ogtitle=html.escape(f"{titlu} — {personaj}".strip(" —")),
        desc=html.escape(desc),
        schema_titlu=json.dumps(titlu, ensure_ascii=False),
        schema_desc=json.dumps(desc, ensure_ascii=False),
        data=data, data_ro=data_ro(data),
        personaj=html.escape(personaj),
        titlu=html.escape(titlu),
        subtitlu=html.escape(subtitlu),
        continut=continut,
        help_box=(HELP_BOX if e.get("resurse_criza") else ""),
        prev_link=prev_link, next_link=next_link,
        nav=NAV, footer=FOOTER,
        robots=('\n  <meta name="robots" content="noindex">' if ascuns else ""),
    )
    open(os.path.join(OUTDIR, f"{ep}.html"), "w", encoding="utf-8").write(page)

# ---- pre-randare carduri in pagina-lista /note-din-cabinet ----
# Cardurile episoadelor se scriu STATIC in HTML (grupate pe personaj), intre
# marcajele <!-- CARDURI:START --> ... <!-- CARDURI:END -->. Astfel pagina e
# complet statica: crawlabila fara JavaScript, fara fetch, zero intretinere manuala.
def build_arcs_html(eps):
    arcs, cur = [], None
    for e in eps:
        p = e.get("personaj", "")
        if cur is None or cur["personaj"] != p:
            cur = {"personaj": p, "eps": []}
            arcs.append(cur)
        cur["eps"].append(e)
    blocuri = []
    for arc in arcs:
        n = len(arc["eps"])
        cuv = "episod" if n == 1 else "episoade"
        carduri = []
        for e in arc["eps"]:
            carduri.append(
                f'          <a href="/note-din-cabinet/{e["episod"]}" class="ep-card">\n'
                f'            <div class="ep-num">{e["episod"]}<small>Ep</small></div>\n'
                f'            <div class="ep-body">\n'
                f'              <h3>{html.escape(e["titlu"])}</h3>\n'
                f'              <p class="ep-card-sub">{html.escape(e.get("subtitlu",""))}</p>\n'
                f'            </div>\n'
                f'            <span class="ep-go">Citește →</span>\n'
                f'          </a>')
        blocuri.append(
            '      <div class="arc">\n'
            '        <div class="arc-head">\n'
            f'          <span class="arc-name">{html.escape(arc["personaj"])}</span>\n'
            f'          <span class="arc-sub">{n} {cuv}</span>\n'
            '        </div>\n'
            '        <div class="ep-list">\n'
            + "\n".join(carduri) + "\n"
            '        </div>\n'
            '      </div>')
    return "\n".join(blocuri)

_LISTA = "note-din-cabinet.html"
_html = open(_LISTA, encoding="utf-8").read()
_html, _n = re.subn(r'(<!-- CARDURI:START[^>]*-->).*?(<!-- CARDURI:END -->)',
                    lambda m: m.group(1) + "\n" + build_arcs_html(vizibile) + "\n      " + m.group(2),
                    _html, count=1, flags=re.S)
assert _n == 1, f"Marcajele CARDURI nu au fost gasite in {_LISTA}"
open(_LISTA, "w", encoding="utf-8").write(_html)

# indexul JSON nu mai e necesar (pagina e statica) — il stergem daca a ramas
if os.path.exists("note-din-cabinet-index.json"):
    os.remove("note-din-cabinet-index.json")

# ---- sitemap complet (pagini + articole + episoade) ----
arts = json.load(open("articole.json", encoding="utf-8"))
pagini = [
    ("/", "monthly", "1.0", "2026-06-27"),
    ("/barbati", "monthly", "0.9", TODAY),
    ("/cu-cine-vorbesti", "weekly", "0.8", "2026-11-05"),
    ("/femei", "monthly", "0.8", "2026-06-27"),
    ("/terapie-cuplu", "monthly", "0.9", TODAY),
    ("/despre", "monthly", "0.7", "2026-06-27"),
    ("/blog", "weekly", "0.8", TODAY),
    ("/note-din-cabinet", "weekly", "0.8", TODAY),
    ("/intrebari-frecvente", "monthly", "0.7", "2026-06-27"),
    ("/preturi", "monthly", "0.8", TODAY),
    ("/contact", "monthly", "0.6", "2026-04-28"),
    ("/atacuri-de-panica", "monthly", "0.9", "2026-11-26"),
    ("/depresie", "monthly", "0.9", "2026-12-30"),
    ("/anxietate", "monthly", "0.9", "2027-01-01"),
    ("/burnout", "monthly", "0.9", "2027-01-01"),
    ("/ghid-anxietate", "monthly", "0.7", "2026-11-02"),
    ("/terapie-online-romani-strainatate.html", "monthly", "0.7", "2026-11-04"),
    ("/en", "monthly", "0.8", "2026-11-23"),
]
lines = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
def url(loc, lm, cf, pr):
    return ["  <url>", f"    <loc>{loc}</loc>", f"    <lastmod>{lm}</lastmod>",
            f"    <changefreq>{cf}</changefreq>", f"    <priority>{pr}</priority>", "  </url>"]
for cale, cf, pr, lm in pagini:
    lines += url(BASE + cale, lm, cf, pr)
for a in arts:
    lines += url(f"{BASE}/blog/{a['id']}", a.get("data", TODAY), "monthly", "0.7")
for e in vizibile:
    lines += url(f"{BASE}/note-din-cabinet/{e['episod']}", e.get("data", TODAY), "monthly", "0.7")
lines.append("</urlset>")
open("sitemap.xml", "w", encoding="utf-8").write("\n".join(lines) + "\n")

print(f"OK — {len(eps)} pagini episoade in /{OUTDIR}/")
for e in eps:
    if e not in vizibile:
        print(f"  Ep {e['episod']} IN AVANS: doar link direct, public de la {e['vizibil_de_la']}")
print(f"Sitemap: {len(pagini)} pagini + {len(arts)} articole + {len(vizibile)} episoade = {len(pagini)+len(arts)+len(vizibile)} URL-uri")
