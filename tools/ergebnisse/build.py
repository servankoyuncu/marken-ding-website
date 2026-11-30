#!/usr/bin/env python3
"""Erzeugt die Ergebnis-Seiten (Factsheets) aus tools/ergebnisse/daten/*.json.

Aufruf aus dem Website-Ordner:
    python3 tools/ergebnisse/build.py
    npm run build:css

Erzeugt pages/ergebnisse.html (Übersicht) und pages/ergebnisse-<slug>.html pro Kunde.
Die Seiten sind bewusst nicht verlinkt und nicht in Google (noindex), sie werden beim
Pitchen als Link verschickt: marken-ding.com/ergebnisse und /ergebnisse/<slug>
(Kurzlinks in netlify.toml). Deshalb verwenden alle Pfade absolute URLs.
Die erzeugten Seiten nicht von Hand bearbeiten: Änderungen gehören in die JSON-Daten
oder in dieses Script.
"""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATEN = Path(__file__).resolve().parent / "daten"
PAGES = ROOT / "pages"
SITE = "https://marken-ding.com"
WHATSAPP = "https://wa.me/41767861575"

ICONS = ("add,arrow_downward,arrow_forward,brush,call,campaign,chat,check_circle,close,"
         "content_copy,done,done_all,edit_document,format_quote,forum,handshake,link,"
         "location_on,mail,mark_email_read,menu,monitoring,movie_edit,play_arrow,schedule,"
         "send,south,swipe")


def e(text):
    return escape(str(text), quote=True)


def zahl(n):
    """12345 -> 12'345 (Schweizer Schreibweise wie auf der restlichen Website)."""
    return f"{int(n):,}".replace(",", "'")


# ---------------------------------------------------------------- Seitengerüst

def head(title, description, url, breadcrumb, extra_schema=None):
    crumbs = [{"@type": "ListItem", "position": i + 1, "name": n, "item": u}
              for i, (n, u) in enumerate(breadcrumb)]
    graph = [{"@type": "BreadcrumbList", "itemListElement": crumbs}]
    if extra_schema:
        graph.append(extra_schema)
    schema = json.dumps({"@context": "https://schema.org", "@graph": graph},
                        ensure_ascii=False, indent=2)
    return f"""<!DOCTYPE html>
<html class="dark scroll-smooth" lang="de-CH">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="robots" content="noindex, nofollow">
  <!-- Open Graph -->
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/assets/images/og-image.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="MarkenDing — Social Media Agentur aus Zürich">
  <meta property="og:site_name" content="MarkenDing">
  <meta property="og:locale" content="de_CH">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{SITE}/assets/images/og-image.png">
  <link rel="icon" type="image/png" sizes="48x48" href="../assets/images/logo-48.png">
  <link rel="icon" type="image/png" sizes="192x192" href="../assets/images/logo-192.png">
  <link rel="apple-touch-icon" href="../assets/images/logo-180.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;700;800;900&family=Inter:wght@400;700&display=swap" rel="stylesheet">
  <link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@24,400,0,0&icon_names={ICONS}&display=block" rel="stylesheet">
  <link rel="stylesheet" href="../css/styles.css?v=20261129">

  <script type="application/ld+json">
{schema}
  </script>
  <script defer src="https://cloud.umami.is/script.js" data-website-id="48847a11-dd8b-4c41-bafe-4b8032696276"></script>
</head>
<body class="text-stark-white font-body overflow-x-hidden">
  <div id="canvas-container"></div>
  <div class="content-wrapper">
    <header class="fixed top-0 w-full z-50 header-floating transition-all duration-300">
      <div class="flex justify-between items-center px-margin-mobile md:px-8 py-4 max-w-container-max mx-auto">
        <div class="flex items-center gap-4">
          <button class="md:hidden text-stark-white hover:text-bronze transition-colors duration-200" aria-label="Menü öffnen"><span class="material-symbols-outlined">menu</span></button>
          <a class="flex items-center gap-3" href="../index.html"><img alt="MarkenDing Logo" class="h-10 w-10 object-contain" src="../assets/images/logo-96.png" width="48" height="48"><span class="font-heading text-2xl font-black text-stark-white tracking-tighter hidden md:block uppercase">MarkenDing</span></a>
        </div>
        <nav class="hidden md:flex items-center gap-10 font-label-bold text-label-bold uppercase tracking-widest">
          <a class="text-stark-white hover:text-bronze transition-colors duration-200" href="../index.html">Home</a>
          <a class="text-stark-white hover:text-bronze transition-colors duration-200" href="about.html">Über uns</a>
          <a class="text-stark-white hover:text-bronze transition-colors duration-200" href="angebot.html">Angebot</a>
        </nav>
        <a class="btn-brutal bg-bronze/10 border border-bronze text-bronze px-6 py-3 font-label-bold uppercase tracking-widest hover:bg-bronze hover:text-obsidian flex items-center gap-2" href="kontakt.html">Kontakt</a>
      </div>
    </header>

    <main class="pt-[160px] md:pt-[220px]">
"""


FOOT = """    </main>

    <footer class="bg-obsidian w-full py-20 border-t border-dim-gray text-stark-white relative z-10">
      <div class="max-w-container-max mx-auto px-margin-mobile md:px-gutter">
        <div class="grid grid-cols-1 md:grid-cols-4 gap-16 mb-20">
          <div class="md:col-span-1 flex flex-col items-start space-y-6">
            <a class="flex items-center gap-4 mb-4" href="../index.html"><img alt="MarkenDing Logo" class="h-12 w-12 object-contain" src="../assets/images/logo-96.png" width="48" height="48"><span class="font-display text-2xl font-black uppercase tracking-tighter">MarkenDing</span></a>
            <p class="text-secondary font-body text-sm leading-relaxed border-l border-bronze/30 pl-4">Social Media, das Kunden bringt — gemacht in Zürich.</p>
            <div class="flex gap-6 pt-6">
              <a class="text-secondary hover:text-bronze transition-colors duration-300 font-label-bold border border-dim-gray p-3 hover:border-bronze" href="https://www.instagram.com/marken.ding/" target="_blank" rel="noopener" title="Instagram">IG</a>
              <a class="text-secondary hover:text-bronze transition-colors duration-300 font-label-bold border border-dim-gray p-3 hover:border-bronze" href="https://www.tiktok.com/@markending101" target="_blank" rel="noopener" title="TikTok">TT</a>
              <a class="text-secondary hover:text-bronze transition-colors duration-300 font-label-bold border border-dim-gray p-3 hover:border-bronze" href="https://www.linkedin.com/company/markendingens/" target="_blank" rel="noopener" title="LinkedIn">IN</a>
            </div>
          </div>
          <div>
            <h4 class="font-label-bold text-label-bold uppercase tracking-[0.2em] text-bronze mb-8 flex items-center gap-2"><span class="h-[1px] w-4 bg-bronze block"></span> Unternehmen</h4>
            <ul class="flex flex-col items-start space-y-4 font-body">
              <li><a class="text-secondary hover:text-stark-white hover:pl-2 transition-all duration-300 uppercase text-sm tracking-wider" href="about.html">Über uns</a></li>
              <li><a class="text-secondary hover:text-stark-white hover:pl-2 transition-all duration-300 uppercase text-sm tracking-wider" href="kontakt.html">Kontakt</a></li>
            </ul>
          </div>
          <div>
            <h4 class="font-label-bold text-label-bold uppercase tracking-[0.2em] text-bronze mb-8 flex items-center gap-2"><span class="h-[1px] w-4 bg-bronze block"></span> Services</h4>
            <ul class="flex flex-col items-start space-y-4 font-body">
              <li><a class="text-secondary hover:text-stark-white hover:pl-2 transition-all duration-300 uppercase text-sm tracking-wider" href="angebot.html#leistungen">Leistungen</a></li>
              <li><a class="text-secondary hover:text-stark-white hover:pl-2 transition-all duration-300 uppercase text-sm tracking-wider" href="gastronomie.html">Für Gastronomie</a></li>
              <li><a class="text-secondary hover:text-stark-white hover:pl-2 transition-all duration-300 uppercase text-sm tracking-wider" href="angebot.html#pakete">Pakete &amp; Preise</a></li>
              <li><a class="text-secondary hover:text-stark-white hover:pl-2 transition-all duration-300 uppercase text-sm tracking-wider" href="angebot.html#faq">Häufige Fragen</a></li>
            </ul>
          </div>
          <div>
            <h4 class="font-label-bold text-label-bold uppercase tracking-[0.2em] text-bronze mb-8 flex items-center gap-2"><span class="h-[1px] w-4 bg-bronze block"></span> Rechtliches</h4>
            <ul class="flex flex-col items-start space-y-4 font-body">
              <li><a class="text-secondary hover:text-stark-white hover:pl-2 transition-all duration-300 uppercase text-sm tracking-wider" href="impressum.html">Impressum</a></li>
              <li><a class="text-secondary hover:text-stark-white hover:pl-2 transition-all duration-300 uppercase text-sm tracking-wider" href="datenschutz.html">Datenschutz</a></li>
            </ul>
          </div>
        </div>
        <div class="border-t border-dim-gray pt-8 flex flex-col md:flex-row justify-between items-center text-xs text-tertiary font-body uppercase tracking-widest">
          <p>© 2026 MarkenDing. Alle Rechte vorbehalten.</p>
          <p class="mt-4 md:mt-0 flex items-center gap-2">Gemacht in Zürich</p>
        </div>
      </div>
    </footer>
  </div>

  <script>
    document.addEventListener('DOMContentLoaded', () => {
      const observer = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => { if (entry.isIntersecting) { entry.target.classList.add('is-visible'); observer.unobserve(entry.target); } });
      }, { root: null, rootMargin: '0px', threshold: 0.15 });
      document.querySelectorAll('.reveal-on-scroll').forEach(el => observer.observe(el));

      const header = document.querySelector('header');
      window.addEventListener('scroll', () => {
        if (window.scrollY > 50) { header.classList.add('bg-obsidian/90'); header.classList.remove('bg-obsidian/70'); }
        else { header.classList.remove('bg-obsidian/90'); header.classList.add('bg-obsidian/70'); }
      });
    });
  </script>
<script src="../js/main.js"></script>
<script src="../js/background.js" defer></script>
</body>
</html>
"""


def section_head(kicker, title_html, text=""):
    p = (f'\n          <p class="font-body text-body-lg text-secondary max-w-2xl border-l border-bronze/30 pl-6 py-2">{e(text)}</p>'
         if text else "")
    return f"""        <div class="mb-14 reveal-on-scroll">
          <div class="section-accent"><span class="font-label-bold text-label-bold text-bronze uppercase tracking-[0.2em]">{e(kicker)}</span></div>
          <h2 class="font-display text-headline-lg md:text-headline-xl uppercase tracking-tight mb-6">{title_html}</h2>{p}
        </div>
"""


def cta(kunde_slug):
    return f"""      <!-- CTA -->
      <section class="brutal-border border-y border-bronze bg-obsidian py-32 relative z-10 overflow-hidden">
        <div class="max-w-container-max mx-auto px-margin-mobile md:px-gutter text-center flex flex-col items-center reveal-on-scroll relative z-10">
          <span class="font-label-bold text-label-bold uppercase tracking-[0.3em] block mb-8 text-bronze">Das willst du auch?</span>
          <h2 class="font-display text-headline-xl md:text-display-md mb-10 max-w-4xl tracking-tighter uppercase leading-[0.9]">
            Lass uns dein nächstes <br/><span class="gold-glow-text italic lowercase" data-text="ding">ding</span> starten.
          </h2>
          <p class="font-body text-xl mb-12 max-w-2xl text-secondary">Unverbindliches Erstgespräch: Wir zeigen dir, was Social Media für deinen Betrieb bringen kann.</p>
          <div class="flex flex-col sm:flex-row gap-6 w-full sm:w-auto">
            <a class="btn-brutal bg-bronze text-obsidian px-10 py-5 font-label-bold uppercase tracking-widest hover:bg-stark-white transition-colors duration-300 flex items-center justify-center gap-3" href="kontakt.html" data-umami-event="ergebnis-kontakt" data-umami-event-kunde="{kunde_slug}">
              Erstgespräch anfragen
              <span class="material-symbols-outlined">arrow_forward</span>
            </a>
            <a class="btn-brutal border border-dim-gray bg-obsidian/50 text-stark-white px-10 py-5 font-label-bold uppercase tracking-widest hover:border-bronze hover:text-bronze flex items-center justify-center gap-3" href="{WHATSAPP}" target="_blank" rel="noopener" data-umami-event="whatsapp-ergebnisse" data-umami-event-kunde="{kunde_slug}">
              WhatsApp
              <span class="material-symbols-outlined">chat</span>
            </a>
          </div>
        </div>
      </section>
"""


# ---------------------------------------------------------------- Factsheet

def status_badge(k):
    if k["status"] == "abgeschlossen":
        return ('<span class="inline-flex items-center gap-2 whitespace-nowrap shrink-0 border border-dim-gray px-3 py-1 text-xs font-label-bold uppercase tracking-widest text-tertiary">'
                'Projekt abgeschlossen</span>')
    return ('<span class="inline-flex items-center gap-2 whitespace-nowrap shrink-0 border border-bronze/60 px-3 py-1 text-xs font-label-bold uppercase tracking-widest text-bronze">'
            '<span class="w-2 h-2 rounded-full bg-bronze inline-block"></span>Laufende Betreuung</span>')


def betreuung_text(k):
    if k.get("betreuung_text"):
        return k["betreuung_text"]
    if k["status"] == "abgeschlossen":
        return f'Betreut {k["zeitraum"]}'
    if k.get("seit"):
        return f'Betreut seit {k["seit"]}'
    return f'Zeitraum: {k["zeitraum"]}'


def render_hero(k):
    kanaele = " · ".join(k["kanaele"])
    return f"""      <!-- HERO -->
      <section class="max-w-container-max mx-auto px-margin-mobile md:px-gutter mb-32 relative">
        <a class="inline-flex items-center gap-2 text-tertiary hover:text-bronze font-label-bold text-xs uppercase tracking-widest mb-12" href="/ergebnisse"><span class="material-symbols-outlined text-base rotate-180">arrow_forward</span>Alle Ergebnisse</a>
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-12 items-end reveal-on-scroll">
          <div class="lg:col-span-7">
            <div class="flex flex-wrap items-center gap-4 mb-8">
              {status_badge(k)}
              <span class="text-tertiary text-xs font-label-bold uppercase tracking-widest">Stand: {e(k["stand"])}</span>
            </div>
            <img src="../assets/images/clients/{e(k["logo"])}" alt="{e(k["name"])} Logo" class="case-logo {e(k["logo_klasse"])} mb-10" width="200" height="96">
            <h1 class="font-display text-headline-xl md:text-display-md tracking-tighter uppercase leading-[0.9] mb-8">{e(k["name"])}</h1>
            <ul class="flex flex-wrap gap-x-8 gap-y-3 text-secondary font-body text-sm">
              <li class="flex items-center gap-2"><span class="material-symbols-outlined text-bronze text-lg">location_on</span>{e(" · ".join(x for x in [k.get("ort", ""), k["branche"]] if x))}</li>
              <li class="flex items-center gap-2"><span class="material-symbols-outlined text-bronze text-lg">schedule</span>{e(betreuung_text(k))}</li>
              <li class="flex items-center gap-2"><span class="material-symbols-outlined text-bronze text-lg">monitoring</span>{e(kanaele)}</li>
            </ul>
          </div>
          <div class="lg:col-span-5 lg:border-l lg:border-dim-gray lg:pl-12">
            <p class="font-display font-black text-[64px] md:text-stat-number text-bronze leading-none tracking-tighter mb-3">{e(k["hero"]["zahl"])}</p>
            <p class="font-display text-xl md:text-2xl uppercase mb-6">{e(k["hero"]["label"])}</p>
            <p class="text-secondary font-body leading-relaxed">{e(k["hero"]["text"])}</p>
          </div>
        </div>
      </section>
"""


def render_kpis(k):
    cards = []
    for kpi in k["kpis"]:
        farbe = "text-bronze" if kpi.get("highlight") else "text-stark-white"
        cards.append(f"""          <div class="brutal-border bg-obsidian/60 backdrop-blur-sm p-8 reveal-on-scroll">
            <p class="font-display font-black text-4xl md:text-5xl {farbe} tracking-tighter leading-none mb-4">{e(kpi["wert"])}</p>
            <p class="font-label-bold text-label-bold uppercase tracking-widest text-stark-white mb-2">{e(kpi["label"])}</p>
            <p class="text-tertiary text-sm font-body">{e(kpi.get("sub", ""))}</p>
          </div>""")
    return f"""      <!-- KENNZAHLEN -->
      <section class="border-y border-dim-gray bg-obsidian/80 relative z-10">
        <div class="max-w-container-max mx-auto px-margin-mobile md:px-gutter py-20">
          <p class="font-label-bold text-label-bold text-bronze uppercase tracking-[0.2em] mb-10 reveal-on-scroll">Auf einen Blick</p>
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
{chr(10).join(cards)}
          </div>
        </div>
      </section>
"""


def render_videos(k):
    v = k.get("videos")
    if not v:
        return ""
    rows = []
    if v["modus"] == "plattformen":
        top = max(x["tiktok"] + x["instagram"] for x in v["liste"])
        for x in v["liste"]:
            total = x["tiktok"] + x["instagram"]
            tt = x["tiktok"] / top * 100
            ig = x["instagram"] / top * 100
            detail = " · ".join(p for p in [
                f'TikTok {zahl(x["tiktok"])}' if x["tiktok"] else "",
                f'Instagram {zahl(x["instagram"])}' if x["instagram"] else ""] if p)
            rows.append(f"""            <li class="grid grid-cols-1 md:grid-cols-12 gap-2 md:gap-6 items-center">
              <span class="md:col-span-3 font-body text-sm text-stark-white md:text-right">«{e(x["titel"])}»</span>
              <div class="md:col-span-9 flex items-center gap-4">
                <div class="flex-1 flex h-7 bg-stark-white/5">
                  <span class="bar-gold h-full" style="width:{tt:.1f}%"></span><span class="bar-light h-full" style="width:{ig:.1f}%"></span>
                </div>
                <span class="w-44 shrink-0"><b class="font-display text-lg">{zahl(total)}</b><span class="block text-tertiary text-xs">{e(detail)}</span></span>
              </div>
            </li>""")
        legende = ('<span class="flex items-center gap-2"><span class="w-3 h-3 bar-gold inline-block"></span>TikTok</span>'
                   '<span class="flex items-center gap-2"><span class="w-3 h-3 bar-light inline-block"></span>Instagram</span>')
    else:
        top = max(x["wert"] for x in v["liste"])
        for x in v["liste"]:
            klasse = "bar-gold" if x.get("gesicht", True) else "bar-neutral"
            rows.append(f"""            <li class="grid grid-cols-1 md:grid-cols-12 gap-2 md:gap-6 items-center">
              <span class="md:col-span-3 font-body text-sm text-stark-white md:text-right">«{e(x["titel"])}»</span>
              <div class="md:col-span-9 flex items-center gap-4">
                <div class="flex-1 flex h-7 bg-stark-white/5"><span class="{klasse} h-full" style="width:{x["wert"] / top * 100:.1f}%"></span></div>
                <b class="w-40 shrink-0 font-display text-lg">{zahl(x["wert"])}</b>
              </div>
            </li>""")
        if v["modus"] == "gesicht":
            legende = ('<span class="flex items-center gap-2"><span class="w-3 h-3 bar-gold inline-block"></span>Mit Person vor der Kamera</span>'
                       '<span class="flex items-center gap-2"><span class="w-3 h-3 bar-neutral inline-block"></span>Nur Produkt oder Logo</span>')
        else:  # "einfach": eine Plattform, eine Farbe
            legende = f'<span class="flex items-center gap-2"><span class="w-3 h-3 bar-gold inline-block"></span>{e(v.get("plattform", ""))}</span>'
    return f"""      <!-- VIDEOS -->
      <section class="max-w-container-max mx-auto px-margin-mobile md:px-gutter py-section-gap relative z-10">
{section_head("Top-Videos", e(v["titel"]), v["text"])}        <div class="flex flex-wrap gap-6 text-xs text-secondary font-body uppercase tracking-widest mb-8 reveal-on-scroll">{legende}</div>
        <ol class="space-y-5 reveal-on-scroll">
{chr(10).join(rows)}
        </ol>
        <p class="text-tertiary text-xs font-body mt-8">Aufrufe pro Video, Stand {e(k["stand"])}.{(" " + e(v["fussnote"])) if v.get("fussnote") else ""}</p>
      </section>
"""


def render_reels(k):
    r = k.get("reels")
    if not r:
        return ""
    cards = "\n".join(f"""          <div class="brutal-border bg-obsidian/60 backdrop-blur-sm p-8 reveal-on-scroll">
            <p class="font-label-bold text-xs uppercase tracking-[0.2em] text-bronze mb-4">Reel {i + 1}</p>
            <h3 class="font-display text-xl mb-3">{e(x["titel"])}</h3>
            <p class="text-secondary font-body text-sm leading-relaxed">{e(x["text"])}</p>
          </div>""" for i, x in enumerate(r["liste"]))
    return f"""      <!-- REELS -->
      <section class="max-w-container-max mx-auto px-margin-mobile md:px-gutter py-section-gap relative z-10">
{section_head("Content", e(r["titel"]), r["text"])}        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
{cards}
        </div>
      </section>
"""


def render_trichter(k):
    t = k.get("trichter")
    if not t:
        return ""
    top = t["stufen"][0]["wert"]
    rows = []
    for i, s in enumerate(t["stufen"]):
        # Logarithmisch, damit auch 490 von 130'400 noch sichtbar bleibt

        breite = s["wert"] / top * 60  # linear, damit die Proportionen ehrlich bleiben
        opacity = ["", " opacity-75", " opacity-50"][min(i, 2)]
        sub = f' · <span class="text-tertiary">{e(s["sub"])}</span>' if s["sub"] else ""
        rows.append(f"""          <li class="flex flex-col md:flex-row md:items-center gap-3">
            <span class="bar-gold{opacity} h-12 flex items-center px-5 font-display font-black text-xl text-obsidian" style="width:{breite:.1f}%;min-width:7rem">{zahl(s["wert"])}</span>
            <span class="font-body text-sm text-stark-white"><b class="font-label-bold uppercase tracking-widest">{e(s["label"])}</b>{sub}</span>
          </li>""")
    return f"""      <!-- TRICHTER -->
      <section class="max-w-container-max mx-auto px-margin-mobile md:px-gutter pt-section-gap relative z-10">
{section_head("TikTok", e(t["titel"]))}        <ol class="space-y-3 reveal-on-scroll">
{chr(10).join(rows)}
        </ol>
      </section>
"""


def render_paid(k):
    p = k.get("paid")
    if not p:
        return ""
    rows = "\n".join(f"""              <tr class="border-b border-dim-gray">
                <td class="py-4 pr-4">{e(c["name"])}</td>
                <td class="py-4 px-4 text-right">{zahl(c["reichweite"])}</td>
                <td class="py-4 px-4 text-right">{zahl(c["impressionen"])}</td>
                <td class="py-4 pl-4 text-right">{e(c["frequenz"])}</td>
              </tr>""" for c in p["kampagnen"])
    return f"""      <!-- PAID -->
      <section class="border-y border-dim-gray bg-obsidian/80 relative z-10">
        <div class="max-w-container-max mx-auto px-margin-mobile md:px-gutter py-section-gap">
{section_head("Paid Social", e(p["titel"]), p["text"])}          <div class="overflow-x-auto reveal-on-scroll">
            <table class="w-full font-body text-sm min-w-[560px]">
              <thead>
                <tr class="border-b border-bronze text-tertiary text-xs uppercase tracking-widest">
                  <th class="text-left font-normal py-3 pr-4">Kampagne</th>
                  <th class="text-right font-normal py-3 px-4">Reichweite</th>
                  <th class="text-right font-normal py-3 px-4">Impressionen</th>
                  <th class="text-right font-normal py-3 pl-4">Ø Kontakte pro Person</th>
                </tr>
              </thead>
              <tbody>
{rows}
                <tr class="font-bold">
                  <td class="py-4 pr-4">Total</td>
                  <td class="py-4 px-4 text-right">{e(p["total_reichweite"])}</td>
                  <td class="py-4 px-4 text-right text-bronze">{zahl(p["total_impressionen"])}</td>
                  <td></td>
                </tr>
              </tbody>
            </table>
          </div>
          <p class="text-tertiary text-xs font-body mt-6 max-w-2xl">{e(p["hinweis"])}</p>
        </div>
      </section>
"""


def render_zuschauer(k):
    z = k.get("zuschauer")
    if not z:
        return ""
    rows = "\n".join(f"""            <li class="grid grid-cols-12 gap-4 items-center">
              <span class="col-span-4 md:col-span-3 text-sm">{e(x["label"])}</span>
              <span class="col-span-6 md:col-span-7 h-3 bg-stark-white/5"><span class="bar-gold h-full block" style="width:{x["wert"]:.1f}%"></span></span>
              <span class="col-span-2 text-right text-sm">{str(x["wert"]).replace(".", ",")} %</span>
            </li>""" for x in z["liste"])
    return f"""      <!-- ZUSCHAUER -->
      <section class="max-w-container-max mx-auto px-margin-mobile md:px-gutter pb-section-gap relative z-10">
        <div class="max-w-3xl reveal-on-scroll">
          <p class="font-label-bold text-label-bold text-bronze uppercase tracking-[0.2em] mb-8">{e(z["titel"])}</p>
          <ul class="space-y-4 font-body mb-8">
{rows}
          </ul>
          <p class="text-secondary font-body">{e(z["text"])}</p>
        </div>
      </section>
"""


def render_lokal(k):
    l = k.get("lokal")
    if not l:
        return ""
    return f"""      <!-- LOKAL -->
      <section class="max-w-container-max mx-auto px-margin-mobile md:px-gutter pb-section-gap relative z-10">
        <div class="brutal-border bg-obsidian/60 backdrop-blur-sm p-10 md:p-14 grid grid-cols-1 md:grid-cols-12 gap-8 items-center reveal-on-scroll">
          <p class="md:col-span-4 font-display font-black text-[80px] md:text-[120px] text-bronze leading-none tracking-tighter">{e(l["zahl"])}</p>
          <div class="md:col-span-8">
            <p class="font-label-bold text-label-bold text-bronze uppercase tracking-[0.2em] mb-4">{e(l["titel"])}</p>
            <p class="font-body text-lg text-stark-white leading-relaxed">{e(l["text"])}</p>
          </div>
        </div>
      </section>
"""


def render_erkenntnisse(k):
    cards = "\n".join(f"""          <div class="brutal-border bg-obsidian/60 backdrop-blur-sm p-10 reveal-on-scroll">
            <p class="font-display font-black text-4xl text-bronze mb-6">0{i + 1}</p>
            <h3 class="font-display text-xl uppercase mb-4">{e(x["titel"])}</h3>
            <p class="text-secondary font-body leading-relaxed">{e(x["text"])}</p>
          </div>""" for i, x in enumerate(k["erkenntnisse"]))
    return f"""      <!-- ERKENNTNISSE -->
      <section class="max-w-container-max mx-auto px-margin-mobile md:px-gutter py-section-gap relative z-10">
{section_head("Was funktioniert hat", 'Warum es <span class="text-bronze italic lowercase">funktioniert.</span>')}        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
{cards}
        </div>
      </section>
"""


def render_datenbasis(k):
    return f"""      <!-- DATENBASIS -->
      <section class="max-w-container-max mx-auto px-margin-mobile md:px-gutter pb-24 relative z-10">
        <div class="border-t border-dim-gray pt-10 max-w-3xl">
          <p class="font-label-bold text-xs uppercase tracking-[0.2em] text-tertiary mb-4">Datenbasis</p>
          <p class="text-tertiary font-body text-sm leading-relaxed mb-4">{e(k["datenbasis"])}</p>
          <p class="text-tertiary font-body text-sm leading-relaxed">Die Zahlen werden mit Einverständnis von {e(k["name"])} veröffentlicht. Werbebudgets und Kosten zeigen wir grundsätzlich nicht. Ergebnisse sind kundenspezifisch und keine Garantie für künftige Ergebnisse.</p>
        </div>
      </section>
"""


def render_weitere(k, alle):
    andere = [x for x in alle if x["slug"] != k["slug"]]
    if not andere:
        return ""
    links = "\n".join(f"""          <a class="brutal-border bg-obsidian/60 p-8 flex items-center justify-between gap-6 group" href="/ergebnisse/{x["slug"]}">
            <span><span class="block font-display text-xl uppercase mb-1">{e(x["name"])}</span><span class="text-tertiary text-sm">{e(x["hero"]["zahl"])} {e(x["hero"]["label"])}</span></span>
            <span class="material-symbols-outlined text-bronze group-hover:translate-x-1 transition-transform">arrow_forward</span>
          </a>""" for x in andere)
    return f"""      <!-- WEITERE -->
      <section class="max-w-container-max mx-auto px-margin-mobile md:px-gutter pb-section-gap relative z-10">
        <p class="font-label-bold text-label-bold text-bronze uppercase tracking-[0.2em] mb-8">Weitere Ergebnisse</p>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
{links}
        </div>
      </section>
"""


def factsheet(k, alle):
    url = f"{SITE}/pages/ergebnisse-{k['slug']}.html"
    title = f"{k['name']}: {k['hero']['zahl']} {k['hero']['label']} | MarkenDing"
    if len(title) > 70:
        title = f"{k['name']}: Social-Media-Ergebnisse | MarkenDing"
    body = "".join([
        render_hero(k), render_kpis(k), render_trichter(k), render_videos(k), render_zuschauer(k),
        render_reels(k), render_paid(k), render_erkenntnisse(k), render_lokal(k),
        render_datenbasis(k), render_weitere(k, alle), cta(k["slug"]),
    ])
    breadcrumb = [("Home", f"{SITE}/"), ("Ergebnisse", f"{SITE}/pages/ergebnisse.html"), (k["name"], url)]
    return head(title, k["meta_description"], url, breadcrumb) + body + FOOT


# ---------------------------------------------------------------- Übersicht

def uebersicht(alle):
    url = f"{SITE}/pages/ergebnisse.html"
    total = sum(k["aufrufe_total"] for k in alle)
    total_gerundet = (f"{total // 1_000_000} Mio." if total >= 10_000_000
                      else zahl(total // 10000 * 10000))
    cards = []
    for k in alle:
        cards.append(f"""          <a class="brutal-border bg-obsidian/60 backdrop-blur-sm p-10 flex flex-col group reveal-on-scroll" href="/ergebnisse/{k["slug"]}">
            <div class="flex items-start justify-between gap-4 mb-10">
              <img src="../assets/images/clients/{e(k["logo"])}" alt="{e(k["name"])} Logo" class="case-logo case-logo-sm min-w-0 {e(k["logo_klasse"])}" width="160" height="72" loading="lazy">
              {status_badge(k)}
            </div>
            <p class="font-display font-black text-5xl md:text-6xl text-bronze tracking-tighter leading-none mb-3">{e(k["hero"]["zahl"])}</p>
            <p class="font-display text-lg uppercase mb-6">{e(k["hero"]["label"])}</p>
            <div class="mt-auto pt-6 border-t border-dim-gray flex items-center justify-between gap-4">
              <span><span class="block font-label-bold text-sm uppercase tracking-widest">{e(k["name"])}</span><span class="text-tertiary text-xs">{e(" · ".join(([k["ort"]] if k.get("ort") else []) + k["kanaele"]))}</span></span>
              <span class="material-symbols-outlined text-bronze group-hover:translate-x-1 transition-transform">arrow_forward</span>
            </div>
          </a>""")
    schema = {
        "@type": "CollectionPage",
        "@id": f"{url}#page",
        "name": "Ergebnisse unserer Kunden",
        "url": url,
        "publisher": {"@id": f"{SITE}/#organization"},
        "hasPart": [{"@type": "WebPage", "name": k["name"], "url": f"{SITE}/pages/ergebnisse-{k['slug']}.html"} for k in alle],
    }
    breadcrumb = [("Home", f"{SITE}/"), ("Ergebnisse", url)]
    description = (f"Echte Zahlen statt Versprechen: über {total_gerundet} Videoaufrufe für Schweizer KMU. "
                   "Die Social-Media-Ergebnisse unserer Kunden, monatlich aktualisiert.")
    body = f"""      <!-- HERO -->
      <section class="max-w-container-max mx-auto px-margin-mobile md:px-gutter mb-32 relative">
        <div class="max-w-4xl reveal-on-scroll">
          <div class="border-l-4 border-bronze pl-4 py-1 mb-8">
            <span class="font-label-bold text-label-bold text-secondary uppercase tracking-[0.2em]">Ergebnisse</span>
          </div>
          <h1 class="font-display text-[44px] sm:text-display-md md:text-display-lg tracking-tighter uppercase leading-[0.85] mb-8">
            Zahlen statt<br/><span class="gold-glow-text font-black italic lowercase" data-text="versprechen.">versprechen.</span>
          </h1>
          <p class="font-body text-body-lg text-tertiary max-w-2xl text-lg md:text-xl border-l border-dim-gray pl-6 py-2">
            Jede Agentur verspricht Reichweite. Wir zeigen sie: Hier findest du die Ergebnisse unserer Kunden, direkt aus den Statistiken von TikTok, Instagram und Meta. Für laufende Kunden aktualisieren wir die Zahlen jeden Monat.
          </p>
        </div>
      </section>

      <!-- TOTAL -->
      <section class="border-y border-dim-gray bg-obsidian/80 relative z-10">
        <div class="max-w-container-max mx-auto px-margin-mobile md:px-gutter py-20 grid grid-cols-1 md:grid-cols-12 gap-8 items-center reveal-on-scroll">
          <p class="md:col-span-7 font-display font-black text-[64px] md:text-[120px] text-stark-white leading-none tracking-tighter">{total_gerundet}+</p>
          <div class="md:col-span-5">
            <p class="font-display text-2xl uppercase text-bronze mb-4">Videoaufrufe</p>
            <p class="text-secondary font-body">für {"einen Kunden" if len(alle) == 1 else f"{len(alle)} Kunden"} auf TikTok, Instagram, Facebook und YouTube, in den jeweils ausgewerteten Zeiträumen.</p>
          </div>
        </div>
      </section>

      <!-- KUNDEN -->
      <section class="max-w-container-max mx-auto px-margin-mobile md:px-gutter py-section-gap relative z-10">
{section_head("Factsheets", 'Kunde für <span class="text-bronze italic lowercase">kunde.</span>', "Pro Kunde die wichtigsten Kennzahlen, die stärksten Videos und was wir daraus gelernt haben.")}        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
{chr(10).join(cards)}
        </div>
        <p class="text-tertiary text-xs font-body mt-10 max-w-3xl">Alle Zahlen werden mit Einverständnis unserer Kunden veröffentlicht, Werbebudgets und Kosten zeigen wir nicht. Ergebnisse sind kundenspezifisch und keine Garantie für künftige Ergebnisse. Die Datenbasis steht auf jedem Factsheet.</p>
      </section>
"""
    return head("Ergebnisse unserer Kunden: Social Media in Zahlen | MarkenDing", description, url, breadcrumb, schema) + body + cta("uebersicht") + FOOT


def absolut(html):
    """Relative Pfade auf absolute umstellen, damit die Seite unter /ergebnisse/<slug> funktioniert."""
    html = html.replace('"../', '"/')
    return re.sub(r'href="(?!https?:|/|#|mailto:|tel:)([^"]+\.html(?:#[^"]*)?)"', r'href="/pages/\1"', html)


def main():
    daten = [json.loads(p.read_text(encoding="utf-8")) for p in DATEN.glob("*.json")]
    alle = sorted((k for k in daten if k.get("veroeffentlichen", True)), key=lambda k: k["reihenfolge"])
    for k in daten:
        if not k.get("veroeffentlichen", True):
            alt = PAGES / f"ergebnisse-{k['slug']}.html"
            if alt.exists():
                alt.unlink()
            print(f"zurückgehalten: {k['slug']}")
    (PAGES / "ergebnisse.html").write_text(absolut(uebersicht(alle)), encoding="utf-8")
    print("pages/ergebnisse.html")
    for k in alle:
        (PAGES / f"ergebnisse-{k['slug']}.html").write_text(absolut(factsheet(k, alle)), encoding="utf-8")
        print(f"pages/ergebnisse-{k['slug']}.html")


if __name__ == "__main__":
    main()
