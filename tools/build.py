#!/usr/bin/env python3
"""Generator for the static site: `python3 tools/build.py` rewrites the HTML pages in the repo root.

Content (apps, texts, legal documents) lives in this file; styles and scripts live in assets/.
"""
import math, os, re, sys, html

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://anton.antonchik.com"
UPDATED = "23 November 2026"
UPDATED_ISO = "2026-11-23"
UPDATED_SHORT = "23 Nov 2026"
SITE_LASTMOD = "2027-01-01"   # last change to the non-document pages (sitemap)
KOFI = "https://ko-fi.com/K3K56CCST"
DEV_EMAIL = "support@antonchik.com"

# ---------------------------------------------------------------- icons
I = {
 "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
 "ext": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="m4 7 8 6 8-6"/></svg>',
 "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3 5 6v6c0 4.2 3 7.6 7 9 4-1.4 7-4.8 7-9V6l-7-3Z"/><path d="m9 12 2 2 4-4"/></svg>',
 "doc": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z"/><path d="M14 3v5h5M9 13h6M9 17h4"/></svg>',
 "life": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="m5.6 5.6 3.6 3.6M14.8 14.8l3.6 3.6M18.4 5.6l-3.6 3.6M9.2 14.8l-3.6 3.6"/></svg>',
 "navcalc": '<img src="/assets/apps/navcalc.webp" alt="NavCalc app icon" width="512" height="512" decoding="async">',
 "pilotiq": '<img src="/assets/apps/pilotiq.webp" alt="Pilotiq app icon" width="512" height="512" decoding="async">',
 "pkg": '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m16 3.5 11 6v13l-11 6-11-6v-13l11-6Z" fill="currentColor" fill-opacity=".12"/><path d="m5 9.5 11 6 11-6M16 15.5v13"/></svg>',
 "apple": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.37 12.6c-.02-2.3 1.88-3.4 1.96-3.46-1.07-1.56-2.73-1.78-3.32-1.8-1.41-.14-2.76.83-3.47.83-.72 0-1.82-.81-3-.79-1.54.02-2.96.9-3.76 2.27-1.6 2.78-.41 6.9 1.15 9.16.76 1.1 1.67 2.34 2.86 2.3 1.15-.05 1.58-.74 2.97-.74 1.38 0 1.77.74 2.98.72 1.23-.02 2.01-1.12 2.76-2.23.87-1.28 1.23-2.52 1.25-2.58-.03-.01-2.4-.92-2.42-3.66l.04-.02ZM14.1 5.86c.63-.77 1.06-1.83.94-2.9-.91.04-2.01.61-2.66 1.37-.58.67-1.1 1.76-.96 2.8 1.02.08 2.05-.52 2.68-1.27Z"/></svg>',
 "play": '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M4.2 2.9 13.5 12l-9.3 9.1c-.3-.2-.5-.6-.5-1.1V4c0-.5.2-.9.5-1.1Z" fill="#5cf0a6"/><path d="m16.6 8.9-3.1 3.1-9.3-9.1c.3-.2.8-.2 1.3.1l11.1 5.9Z" fill="#9fd8ff"/><path d="M16.6 15.1 5.5 21c-.5.3-1 .3-1.3.1l9.3-9.1 3.1 3.1Z" fill="#ff8fa3"/><path d="m20.3 10.9-3.7-2-3.1 3.1 3.1 3.1 3.7-2c1-.6 1-1.6 0-2.2Z" fill="#ffc27a"/></svg>',
 "huawei": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="6" width="16" height="14" rx="3"/><path d="M8.5 6a3.5 3.5 0 0 1 7 0M9 11c0 1.7 1.3 3 3 3s3-1.3 3-3"/></svg>',
 "mark": '<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><defs><linearGradient id="lgF" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a3b7ea"/><stop offset="1" stop-color="#5f7cc6"/></linearGradient></defs><path d="M31.7 85.6A38.3 38.3 0 1 1 68.3 85.6L60.6 62.5H39.4Z" fill="url(#lgF)"/><path d="M50 27.5 57 59H43Z" fill="#ffcf33"/><g fill="none" stroke="#0a3492" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"><path d="M31.7 85.6A38.3 38.3 0 1 1 68.3 85.6"/><path d="M31.7 85.6 50 13.7 68.3 85.6M39.4 62.5H60.6"/></g></svg>',
}

I["flightlines"] = '<img src="/assets/apps/airknot-v2.webp" alt="Airknot app icon" width="512" height="512" decoding="async">'

# ---------------------------------------------------------------- data
APPS = {
 "navcalc": dict(
   name="NavCalc", slug="navcalc", page="/navcalcapp_support/", tint="t-navcalc",
   review=[("Rate on the App Store","https://apps.apple.com/app/id1586660769?action=write-review"),("Rate on Google Play","https://play.google.com/store/apps/details?id=antonchik.anton.navcalcapp")],
   store_names="the App Store and Google Play",
   shot_size=(540, 1174), shot_style="art", shot_tag="2026b",
   shots=[("Final approach profile","Final approach profile with cold temperature correction to Doc 8168"),("Holding pattern","Holding pattern: entry, timing and leg time with the diagram"),
          ("METAR &amp; TAF decoded","METAR and TAF decoded: flight category and every group explained"),("Airport card","Airport card: runways, frequencies, latest METAR and TAF"),
          ("Every tool at hand","Every tool at hand: wind triangle, wind components, holding pattern, turns, segments, fuel and more"),("Corrected altitudes","Corrected altitudes: Standard or Accurate method according to ICAO Doc 8168"),
          ("Your cockpit, your look","Settings: Classic or Modern style, dark, Night mode and three app icons"),("Night mode","Night mode: red on black for a dark cockpit"),
          ("Watched aerodromes","Watched aerodromes: flight category and weather at a glance"),("Reference","Reference: airlines, aircraft types, alphabet, abbreviations, AIRAC and weather codes")],
   tagline="The flight navigation computer, rebuilt for your pocket.",
   short="An aviation calculator and reference for pilots, navigators and dispatchers — wind triangles, holding patterns, approach and cold-temperature corrections, METAR and TAF in plain words, ISA, a complete reference and a NOTAM briefing. No ads, no account. The calculators, aerodromes and the latest METAR and TAF need no purchase.",
   category="Aviation · Utilities", email="navcalc@antonchik.com",
   platforms="iOS · Android",
   stores=[("apple","Download on the","App Store","https://apps.apple.com/app/navcalc/id1586660769"),
           ("play","Get it on","Google Play","https://play.google.com/store/apps/details?id=antonchik.anton.navcalcapp")],
   features=[
     ("Flight","Wind triangle with headwind and crosswind, holding patterns with entry sectors and PANS-OPS turn radius, turns, climb and descent between two points, and QFE height above the aerodrome."),
     ("Approach and cold temperature","A final approach table on QNH or QFE with DME offset, start of descent, DA/MDA and the effective angle (VPA). Altimeter temperature correction per ICAO Doc 8168 Vol III, Standard (up to 4,000 m) or Accurate (up to 11,000 m)."),
     ("Fuel and units","Fuel uplift check: compare the aircraft’s figures with the fuel truck and see the discrepancy in %. A converter for distance, height, speed, vertical speed, gradient, time, pressure, temperature and fuel."),
     ("Meteo","International Standard Atmosphere at any altitude, exact CAS, TAS and Mach, QNH and QFE, pressure and density altitude, cloud base and freezing level."),
     ("Weather in plain words","METAR and TAF for any airport by ICAO or IATA code. Tap any group of a report to read what it means, even if you have never decoded a METAR. Saved reports stay available offline."),
     ("Geodesy","Distance and bearing on WGS-84 or PZ-90, magnetic variation (World Magnetic Model 2025), intersection of radials, distance to the horizon and the elevation of any point."),
     ("Aerodromes and reference","About 13,000 aerodromes with runways and frequencies where available, shown on the map, plus airlines, aircraft types, registration prefixes, about 1,000 abbreviations, METAR and TAF codes, the phonetic alphabet with audio, Morse code and the AIRAC calendar."),
     ("Look and feel","Classic or Modern style, light or dark, and a red-on-black Night mode for night flights. Units in one choice (ICAO, Metric or US), a start screen of your choice, text size from 100 to 140 %, a help button on every screen and shortcuts on the app icon, in English, Russian, Spanish, French and Arabic (beta)."),
     ("NOTAM briefing","Current and upcoming NOTAM on the aerodrome card, with FIR NOTAM within 30 NM where available, for more than 5,000 aerodromes in about 200 countries and territories. Received NOTAM stay on the phone and show offline. A separate subscription, sold apart from NavCalc Pro and not available in every region; the number of aerodromes changes daily and coverage may be incomplete."),
     ("NavCalc Pro","One in-app purchase, no subscription: the final approach profile, a METAR trend table for the last 3 hours, watched and recent aerodromes, saved reports and airport data offline, and background refresh. The calculators, the aerodrome list and the latest METAR and TAF stay free."),
   ],
   faq=[
     ("Does NavCalc show ads or need an account?","No. There are no ads and no account. The calculators, the aerodrome list and the latest METAR and TAF need no purchase. Two things are optional: the one-time NavCalc Pro purchase, and the NOTAM briefing, which is a separate subscription."),
     ("What is the NOTAM briefing, and how much does it cost?","A subscription, separate from NavCalc Pro and not available in every region: current and upcoming NOTAM on the aerodrome card for more than 5,000 aerodromes in about 200 countries and territories, shown offline once received. Monthly, 3-month and yearly plans; the yearly plan can start with a 7-day trial, which the app shows before purchase when it applies. It renews automatically unless cancelled before the end of the period; manage or cancel it in your store account settings. Weather and NOTAM may be missing for some aerodromes, so always check official sources."),
     ("What does NavCalc Pro include, and how do I restore it?","Pro adds the final approach profile, the METAR trend table with the reports of the last 3 hours, watched and recent aerodromes, the history of saved reports, runways and frequencies offline, and background refresh of watched aerodromes. It is a single purchase, not a subscription. To restore it on a new device, use the restore option in the app while signed in to the store account you bought it with."),
     ("Are the calculations suitable for real flight planning?","NavCalc is a training and reference tool. It follows published standards (ICAO Doc 8168, PANS-OPS, the ICAO Standard Atmosphere), but it does not replace approved flight documentation, charts or your aircraft’s navigation equipment. Always verify results against official sources."),
     ("Where does the weather data come from?","METAR and TAF come from aviationweather.gov, the US Aviation Weather Center. It is not an official briefing source: use it for reference only."),
     ("I found a wrong value or a missing abbreviation.","Thank you — please email the details (what you entered, what you expected, and your app version) and it will be corrected in a future update. You can also use “Report a problem” or “Suggest a feature” in About, which open your mail app with a message to the developer; the app sends nothing itself."),
   ],
   legal=[("Privacy Policy","/privacy/navcalc/")],
 ),
 "pilotiq": dict(
   name="Pilotiq", slug="pilotiq", page="/pilotiq_support/", tint="t-pilotiq",
   review=[("Rate on the App Store","https://apps.apple.com/app/id6446788760?action=write-review"),("Rate on Google Play","https://play.google.com/store/apps/details?id=antonchik.anton.pilotiq")],
   store_names="the App Store and Google Play",
   shot_size=(540, 1083), shot_style="device",
   shots=[("Subjects","Subjects of the PPL(A) exam with question counts: air law, communications, meteorology, navigation"),("Practice","A question with instant feedback and a Premium explanation"),
          ("Exam simulation","Exam simulation with a timer: question 1 of 28"),("Study notes","Study notes topics for the PPL(A) exam"),
          ("Reading","A study note: the Chicago Convention, ICAO, EASA and applicable law, with sources")],
   tagline="Your copilot for the ULC theory exam.",
   short="Exam preparation for the Polish ULC theory exam — PPL(A), PPL(H), SPL and BPL. Questions for every subject, exam simulations, spaced repetition and a daily study plan, in Polish with an English preview for PPL(A) and PPL(H).",
   category="Education · Aviation", email="pilotiq@antonchik.com",
   platforms="iOS · Android",
   stores=[("apple","Download on the","App Store","https://apps.apple.com/app/pilotiq-ppl-spl-bpl/id6446788760"),
           ("play","Get it on","Google Play","https://play.google.com/store/apps/details?id=antonchik.anton.pilotiq")],
   features=[
     ("Four licences","PPL(A) aeroplane, PPL(H) helicopter, SPL glider and BPL balloon — questions for every exam subject, separately for each licence."),
     ("Learn with feedback","Instant feedback after every answer, bookmarks, and statistics on coverage and accuracy. The questions work offline."),
     ("Exam simulations","A simulation for every subject, with a history of attempts and an approximate readiness estimate."),
     ("Plan your exam","Set the exam date and a daily goal, keep a study streak and get reminders."),
     ("Free to start, Premium to go further","Free: 30 answers a day and one exam simulation per subject. Premium adds My mistakes, spaced repetition, readiness per subject, and explanations and study notes in all nine subjects, with 82 diagrams — as Lifetime, a 3-month plan with a 3-day free trial, or 1 month."),
     ("Polish &amp; English","The interface is in Polish and English. Questions are in Polish, with an English preview for PPL(A) and PPL(H)."),
   ],
   faq=[
     ("Is Pilotiq affiliated with ULC or EASA?","No. Pilotiq is independent and is not affiliated with, endorsed by or a product of ULC or EASA. The questions come from the publicly available ULC “Przykładowe pytania egzaminacyjne” (sample exam questions, page dated 1 August 2024). The exam itself uses ULC’s current question bank and the regulations in force."),
     ("How accurate is the readiness estimate?","It is approximate and does not guarantee an exam result. The study materials do not replace ATO or DTO training or the current regulations."),
     ("How do I cancel my subscription?","Subscriptions are managed by the store. On iPhone: Settings → your name → Subscriptions → Pilotiq → Cancel. On Android: Google Play → Profile → Payments &amp; subscriptions → Subscriptions → Pilotiq → Cancel. Cancel at least 24 hours before the renewal date to avoid the next charge. Lifetime is a one-time purchase and never renews, so there is nothing to cancel."),
     ("How do I restore my purchase on a new device?","Sign in with the same Apple ID or Google account you used to buy Premium, open Pilotiq and use “Restore purchases” in Profile or on the Premium purchase screen. If it does not work, email support with the date of purchase."),
     ("Can I get a refund?","Payments are processed by Apple or Google, so refunds are handled by them: request one at reportaproblem.apple.com or through your Google Play order history."),
     ("I think an answer in the question bank is wrong.","Please email the question text and the answer you believe is correct — every report is reviewed. In the app you can also use “Report an error” on a question."),
   ],
   legal=[("Terms of Service","/terms/pilotiq/"),("Privacy Policy","/privacy/pilotiq/")],
 ),
 "flightlines": dict(
   name="Airknot", slug="flightlines", page="/airknot_support/", tint="t-flightlines",
   status_row="App Store · Google Play",
   review=[("Rate on the App Store","https://apps.apple.com/app/id6850447491?action=write-review"),("Rate on Google Play","https://play.google.com/store/apps/details?id=com.antonchik.flightlines")],
   store_names="the App Store and Google Play",
   fullname="Airknot: Air Traffic Puzzle",
   tagline="Untangle the skies.",
   short="A calm, clever puzzle about planes and their contrails. Tap a plane and it flies straight ahead; it can only leave if nothing is in its way. Find the right order and clear every plane. Free, with one optional purchase that removes ads.",
   shots=[("Untangle the skies","Level 25: planes and contrails on a calm sky, tap in the right order"),("Two looks","Level 47 in the green radar-scope look"),("Airport of the day","The daily puzzle with the runways of a real airport under the board and a fact about it"),("Many shapes","Level 36: the board in the shape of a plane"),("Sky is clear","Level cleared with three stars and the chain bonus")],
   shot_size=(540, 1170), shot_style="art", shot_tag="2026",
   category="Games · Puzzle", email="airknot@antonchik.com",
   platforms="iOS · Android",
   stores=[("apple","Download on the","App Store","https://apps.apple.com/app/id6850447491"),
           ("play","Get it on","Google Play","https://play.google.com/store/apps/details?id=com.antonchik.flightlines")],
   features=[
     ("Tap a plane, watch it fly","A plane flies straight ahead and can only leave if nothing is in its way up to the edge of the sky. Its white contrail follows like a snake."),
     ("500 levels","From a few planes to a sky of a hundred."),
     ("Every board is solvable","No luck, only order: find the right sequence and clear every plane without a collision."),
     ("Storms, fuel and more","Storms, fuel, fog, restricted airspace and medevac flights keep the puzzles fresh."),
     ("Daily puzzle","A new puzzle every day. Each has a real airport of its own, whose runways show through under the board, and one fact about it."),
     ("Free flight and boosters","Endless new boards after the campaign. Boosters — hint, tow, radar and shield — help when you are stuck."),
     ("ATC radio","English ATC-style radio calls and optional airfield ambience."),
     ("Calm by design","Light and dark design, gentle haptics, and it plays offline."),
     ("Five languages","English, Russian, Polish, Spanish and French."),
   ],
   faq=[
     ("Is Airknot free?","Yes. Everything is free; the game shows ads. One optional in-app purchase, “Remove ads”, removes the ads between levels and adds 10 hints. Rewarded ads stay available if you choose to watch them for an extra booster, an extra attempt or a double daily reward."),
     ("Do I need an account or an internet connection?","No account is needed and the game plays offline. Your progress, stars and streaks are stored on your device only."),
     ("How do I restore my purchase?","Open Settings in the game and tap “Restore purchases” while signed in to the Apple ID or Google account you bought it with. If it does not work, email support with the date of purchase."),
     ("How do I change my ad choices?","In the game, open Settings → Privacy choices to review your consent. On iPhone you can also change tracking permission in Settings → Privacy &amp; Security → Tracking."),
     ("Can I use it to train for air traffic control?","No. Airknot is a puzzle game. It is not air traffic control training and must not be used for real flight or ATC operations. The radio calls are stylised and the airport layouts are simplified."),
   ],
   legal=[("Privacy Policy","/privacy/airknot/"),("Terms of Service","/terms/airknot/")],
 ),
}
ORDER = ["navcalc","pilotiq","flightlines"]

PKGS = [
 ("isa","International Standard Atmosphere for Dart &amp; Flutter. Physical characteristics of a standard or customised atmosphere at any altitude up to 80 km, according to ICAO Doc 7488.","https://pub.dev/packages/isa"),
 ("measures","Type-safe units of measure. Comfortable handling of everyday units, seamless conversions and code that is unambiguous about what a number means.","https://pub.dev/packages/measures"),
]

# ---------------------------------------------------------------- chrome
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Geist:wght@300..700&family=Geist+Mono:wght@400;500&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">'

def head(title, desc, path, body_cls=""):
    url = SITE + path
    return f'''<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#f6f7fb">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
{FONTS}
<link rel="stylesheet" href="/assets/site.css">
<script defer src="/assets/site.js"></script>
</head>
<body class="{body_cls}" id="top">
<div class="ambient" aria-hidden="true"></div>
<header class="nav">
  <div class="nav__inner">
    <a class="brand" href="/" aria-label="Anton Antonchik — home"><span class="brand__mark">{I["mark"]}</span><span>Anton Antonchik</span></a>
    <nav class="nav__links" aria-label="Primary">
      <a href="/#apps">Apps</a><a href="/#open-source">Open source</a><a href="/support/">Support</a><a href="/legal/">Legal</a>
    </nav>
    <div class="nav__end">
      <details class="nav__menu">
        <summary aria-label="Menu"><span></span></summary>
        <nav aria-label="Menu"><a href="/#apps">Apps</a><a href="/#open-source">Open source</a><a href="/support/">Support</a><a href="/legal/">Legal</a></nav>
      </details>
      <a class="btn btn--sm btn--primary" href="mailto:{DEV_EMAIL}">Contact</a>
    </div>
  </div>
</header>
<main>
'''

def foot():
    apps = "".join(f'<li><a href="{APPS[k]["page"]}">{APPS[k]["name"]}</a></li>' for k in ORDER)
    return f'''</main>
<footer class="footer">
  <div class="wrap">
    <div class="footer__grid">
      <div>
        <a class="brand" href="/"><span class="brand__mark">{I["mark"].replace("lgF","lgF2")}</span><span>Anton Antonchik</span></a>
        <p class="muted" style="max-width:34ch;margin:18px 0 0;font-size:14.5px">Independent developer of mobile apps and open-source Dart packages. Built with care, supported personally.</p>
      </div>
      <div><h2 class="footer__h">Apps</h2><ul>{apps}</ul></div>
      <div><h2 class="footer__h">Help</h2><ul><li><a href="/support/">Support</a></li><li><a href="mailto:{DEV_EMAIL}">{DEV_EMAIL}</a></li><li><a href="{KOFI}" target="_blank" rel="noopener">Support my work</a></li></ul></div>
      <div><h2 class="footer__h">Legal</h2><ul><li><a href="/legal/">All documents</a></li><li><a href="/privacy/navcalc/">Privacy · NavCalc</a></li><li><a href="/privacy/pilotiq/">Privacy · Pilotiq</a></li><li><a href="/terms/pilotiq/">Terms · Pilotiq</a></li><li><a href="/privacy/airknot/">Privacy · Airknot</a></li><li><a href="/terms/airknot/">Terms · Airknot</a></li></ul></div>
    </div>
    <div class="footer__big" aria-hidden="true">Antonchik</div>
    <div class="footer__bottom">
      <span>© <span data-year>2026</span> Anton Antonchik · <a href="https://antonchik.com">antonchik.com</a></span>
      <a class="totop" href="#top">Back to top <span aria-hidden="true">↑</span></a>
    </div>
  </div>
</footer>
</body>
</html>
'''

def write(path, content):
    p = os.path.join(ROOT, path.strip("/")) if path.endswith(".html") else os.path.join(ROOT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f: f.write(content)

def stores_html(app):
    out = []
    for icon, small, big, href in app["stores"]:
        out.append(f'<a class="store" href="{href}" target="_blank" rel="noopener">{I[icon]}<span><small>{small}</small><strong>{big}</strong></span></a>')
    return '<div class="stores">' + "".join(out) + '</div>' if out else ""

def chips(app, overview=True, support=True):
    s = f'<a class="link-chip link-chip--accent" href="{app["page"]}">Overview {I["arrow"]}</a>' if overview else ""
    if support: s += f'<a class="link-chip" href="{app["page"]}#support">{I["life"]}Support</a>'
    for t, h in app["legal"]:
        s += f'<a class="link-chip" href="{h}">{I["shield"] if "Privacy" in t else I["doc"]}{t}</a>'
    return s

# ---------------------------------------------------------------- instrument
def instrument():
    """Interactive wind triangle (north-up plotting disc). Vectors are drawn by assets/live.js."""
    C, R = 230, 196
    MONO = 'font-family="Geist Mono, monospace"'
    g = []
    for d in range(0, 360, 5):
        l = 14 if d % 30 == 0 else (8 if d % 10 == 0 else 4)
        a = math.radians(d)
        x1, y1 = C + R*math.sin(a), C - R*math.cos(a)
        x2, y2 = C + (R-l)*math.sin(a), C - (R-l)*math.cos(a)
        op = ".5" if d % 30 == 0 else ".22"
        g.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#0a3492" stroke-opacity="{op}"/>')
    for d in range(0, 360, 30):
        a = math.radians(d)
        x, y = C + (R+16)*math.sin(a), C - (R+16)*math.cos(a)
        t = {0: "N", 90: "E", 180: "S", 270: "W"}.get(d, f"{d//10:02d}")
        col, op = ("#dc1038", "1") if d == 0 else ("#0a3492", "1" if d % 90 == 0 else ".65")
        g.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{col}" fill-opacity="{op}" {MONO} font-size="{14 if d % 90 == 0 else 12}" text-anchor="middle" dominant-baseline="central">{t}</text>')
    plane = "M0 -20C1.9 -20 2.6 -17 2.6 -14L2.6 -5L18 3L18 6.5L2.6 2.5L2.4 11L7 14.5L7 17L0 15.5L-7 17L-7 14.5L-2.4 11L-2.6 2.5L-18 6.5L-18 3L-2.6 -5L-2.6 -14C-2.6 -17 -1.9 -20 0 -20Z"
    cell = lambda cid, lab, out=False: f'<div class="wt__cell{" wt__cell--out" if out else ""}"><small id="{cid}-l">{lab}</small><b id="{cid}">—</b></div>'
    return f'''<div class="card wt rise" data-d="3" id="wt">
  <div class="wt__head"><span class="eyebrow"><span class="dot"></span>Live · Wind triangle</span><span class="wt__tas js-only" id="wt-tas" role="group" aria-label="True airspeed, knots"><span>TAS</span><button type="button" data-tas="120" aria-pressed="false">120</button><button type="button" data-tas="250" class="is-on" aria-pressed="true">250</button><button type="button" data-tas="450" aria-pressed="false">450</button><span>kt</span></span></div>
  <svg class="wt__svg" id="wt-svg" viewBox="-8 -8 476 476" role="group" aria-label="Interactive wind triangle: drag the heading marker on the ring or the tip of the wind arrow">
    <defs><clipPath id="wt-clip"><circle cx="230" cy="230" r="178"/></clipPath></defs>
    <circle cx="230" cy="230" r="196" fill="none" stroke="#0a3492" stroke-opacity=".14"/>
    {"".join(g)}
    <circle cx="230" cy="230" r="70" fill="none" stroke="#0a3492" stroke-opacity=".1" stroke-dasharray="2 6"/>
    <circle cx="230" cy="230" r="140" fill="none" stroke="#0a3492" stroke-opacity=".1" stroke-dasharray="2 6"/>
    <text id="wt-r1" x="235" y="156" fill="#7c859b" {MONO} font-size="10">125</text><text id="wt-r2" x="235" y="86" fill="#7c859b" {MONO} font-size="10">250 kt</text>
    <path d="M230 52v356M52 230h356" stroke="#0a3492" stroke-opacity=".05"/>
    <g clip-path="url(#wt-clip)"><g id="wt-streaks"></g></g>
    <g id="wt-dyn"></g>
    <g id="wt-plane" transform="translate(230 230) rotate(34) scale(.8)"><path d="{plane}" fill="#0a3492" stroke="#fff" stroke-width="1.4" stroke-linejoin="round"/></g>
    <g class="wt__h js-only" id="wt-hA" tabindex="0" role="slider" aria-label="Heading, degrees" aria-valuemin="1" aria-valuemax="360" aria-valuenow="34"><circle r="24" fill="transparent"/><circle class="wt__pulse" r="11" fill="none" stroke="#0a3492"/><circle r="9" fill="#0a3492" stroke="#fff" stroke-width="2"/><circle r="2.6" fill="#fff"/></g>
    <g class="wt__h js-only" id="wt-hG" tabindex="0" role="slider" aria-label="Wind: left and right change direction, up and down change speed" aria-valuemin="0" aria-valuemax="100" aria-valuenow="70"><circle r="26" fill="transparent"/><circle class="wt__pulse" r="15" fill="none" stroke="#7890c8"/><circle r="15" fill="#7890c8" fill-opacity=".16" stroke="#7890c8" stroke-width="1.4"/></g>
  </svg>
  <div class="wt__grid js-only" aria-live="off">
    {cell("wt-hdg","Heading")}{cell("wt-wind","Wind")}{cell("wt-hw","Headwind")}
    {cell("wt-trk","Track",True)}{cell("wt-gs","Groundspeed",True)}{cell("wt-drift","Drift",True)}
  </div>
  <p class="wt__hint js-only">Drag the <b>heading</b> marker or the tip of the <b>wind</b> arrow — the triangle is solved live.</p>
</div>'''

AKD = '''<div class="demo js-only akd" data-akd>
          <div class="demo__bar"><span>Airknot</span><small>Level 1 · try it</small></div>
          <div class="demo__body">
            <div class="akd__top"><div class="akd__att" role="img"></div><div class="akd__left" aria-live="polite"></div></div>
            <div class="akd__wrap"><div class="akd__board"></div><div class="akd__over" hidden></div></div>
            <p class="akd__msg demo__note" aria-live="polite"></p>
            <div class="akd__btns"><button type="button" class="akd__btn" data-akd-hint>Hint</button><button type="button" class="akd__btn" data-akd-restart>Restart</button></div>
          </div>
        </div>'''

DEMOS = {
 "flightlines": AKD,
 "navcalc": '''<div class="demo js-only" id="cv">
          <div class="demo__bar"><span>NavCalc</span><small>Converter · live preview</small></div>
          <div class="demo__body">
            <div class="demo__tabs" id="cv-tabs" role="tablist" aria-label="Quantity"></div>
            <div id="cv-rows" class="cv-rows"></div>
            <p class="demo__note">Type in any field — the others follow.</p>
          </div>
        </div>''',
 "pilotiq": '''<div class="demo js-only" id="qz-box">
          <div class="demo__bar"><span>Exam simulator</span><small id="qz-n">Sample · 1/3</small></div>
          <div class="demo__body" id="qz"></div>
        </div>''',
}

LIVE = {
 "isa": '''<div class="live js-only">
          <div class="live__top"><span>Altitude</span><b id="isa-alt">—</b></div>
          <input class="rng" id="isa-h" type="range" min="0" max="20000" step="100" value="3000" aria-label="Altitude in metres">
          <div class="live__cells live__cells--4">
            <div class="live__cell"><small>Temperature</small><b id="isa-t">—</b></div>
            <div class="live__cell"><small>Pressure</small><b id="isa-p">—</b></div>
            <div class="live__cell"><small>Density</small><b id="isa-rho">—</b></div>
            <div class="live__cell"><small>Sound speed</small><b id="isa-a">—</b></div>
          </div>
          <div class="live__foot" id="isa-layer">—</div>
        </div>''',
 "measures": '''<div class="live js-only">
          <div class="live__top"><span>Pressure (QNH)</span><b id="ms-v">—</b></div>
          <input class="rng" id="ms-h" type="range" min="950" max="1050" step="1" value="1013" aria-label="Pressure in hectopascals">
          <div class="live__cells live__cells--3">
            <div class="live__cell"><small>inHg</small><b id="ms-inhg">—</b></div>
            <div class="live__cell"><small>mmHg</small><b id="ms-mmhg">—</b></div>
            <div class="live__cell"><small>psi</small><b id="ms-psi">—</b></div>
          </div>
          <div class="live__foot">One value, every unit — no ambiguity about what a number means.</div>
        </div>''',
}

# ---------------------------------------------------------------- pages
def page_index():
    desc = "Anton Antonchik — independent developer of NavCalc and Pilotiq, and open-source Dart packages. App support, privacy policies and terms."
    s = head("Anton Antonchik — Independent App Developer", desc, "/")
    s += f'''<section class="hero">
  <div class="grid-bg" aria-hidden="true"></div>
  <div class="wrap">
    <div class="hero__grid">
      <div>
        <span class="eyebrow rise"><span class="dot"></span>Aviation engineer · Independent developer · Flutter</span>
        <h1 class="rise" data-d="1">Precise software<br>for <span class="serif grad">people who&nbsp;fly.</span></h1>
        <p class="lead rise" data-d="2">I design and build focused mobile apps and open-source Dart packages — for pilots, students and anyone who values calm, accurate tools that simply work.</p>
        <div class="hero__cta rise" data-d="3">
          <a class="btn btn--primary" href="#apps">Explore apps {I["arrow"]}</a>
          <a class="btn" href="/support/">Get support</a>
        </div>
      </div>
      {instrument()}
    </div>
    <div class="stats reveal">
      <div class="stat"><div class="stat__v">{len(ORDER)}</div><div class="stat__l">Mobile apps</div></div>
      <div class="stat"><div class="stat__v">2</div><div class="stat__l">Packages on pub.dev</div></div>
      <div class="stat"><div class="stat__v">4</div><div class="stat__l">Exams in Pilotiq</div></div>
      <div class="stat"><div class="stat__v">1:1</div><div class="stat__l">Personal support</div></div>
    </div>
  </div>
</section>

<section class="section" id="apps">
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow reveal"><span class="idx">01</span> / Apps</span>
      <h2 class="reveal">Tools that earn their place on your <span class="serif">home screen.</span></h2>
      <p class="lead reveal" data-d="1">Every app is small on purpose: one job, done precisely, with no clutter. Try a live preview of each right here.</p>
    </div>
    <div class="bento">
'''
    for i, k in enumerate(ORDER):
        a = APPS[k]
        feats = "".join(f'<li><span class="n">{j+1:02d}</span><span><b>{t}</b>{d}</span></li>' for j,(t,d) in enumerate(a["features"][:4]))
        soon = a.get("status") == "soon"
        st = stores_html(a) or (f'<div class="meta-row" style="margin:0"><span class="tag"><i></i>Coming soon · {a["platforms"].replace(" · ", " and ")}</span></div>' if soon else f'<div class="meta-row" style="margin:0"><span class="tag"><i></i>Available on {a["platforms"]}</span></div>')
        if a.get("store_note"):
            st += f'<div class="meta-row" style="margin:0"><span class="tag"><i></i>{a["store_note"]}</span></div>'
        demo = DEMOS.get(k, "")
        s += f'''      <article class="card app app--hero {a["tint"]} reveal">
        <div style="display:flex;flex-direction:column;gap:22px">
          <div class="app__top"><div class="app-icon">{I[k]}</div><div><div class="app__name">{a["name"]}</div><div class="tags"><span class="tag"><i></i>{a["category"].replace("&","&amp;")}</span><span class="tag">{a["platforms"]}</span></div></div></div>
          <p class="app__desc" style="font-size:17px">{a["short"]}</p>
          {st}
          <div class="app__links">{chips(a)}</div>
        </div>
        <div class="app__demo">{demo}<ul class="feature-list{" nojs-only" if demo else ""}">{feats}</ul></div>
      </article>
'''
    s += '''    </div>
  </div>
</section>

<section class="section" id="open-source">
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow reveal"><span class="idx">02</span> / Open source</span>
      <h2 class="reveal">The maths behind the apps, <span class="serif">shared.</span></h2>
      <p class="lead reveal" data-d="1">The engineering core of my aviation apps is published as open-source packages for the Dart &amp; Flutter community. Move the sliders — this is the same maths.</p>
    </div>
    <div class="pkgs">
'''
    for i,(n,d,u) in enumerate(PKGS):
        s += f'''      <article class="card pkg reveal" data-d="{i}">
        <div class="pkg__head"><div class="app__top"><div class="app-icon t-oss">{I["pkg"]}</div><span class="pkg__name">{n}</span></div><a class="link-chip" href="{u}" target="_blank" rel="noopener">pub.dev {I["ext"]}</a></div>
        <p>{d}</p>
        {LIVE[n]}
        <div class="term"><code><span class="p">$</span>flutter pub add {n}</code><button class="copy" type="button" data-copy="flutter pub add {n}">Copy</button></div>
      </article>
'''
    s += f'''    </div>
  </div>
</section>

<section class="section" id="support">
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow reveal"><span class="idx">03</span> / Support</span>
      <h2 class="reveal">A real person <span class="serif">on the other end.</span></h2>
      <p class="lead reveal" data-d="1">Questions, bug reports, feature ideas — write directly. Every message is read and answered personally.</p>
    </div>
    {support_cards()}
    <div style="margin-top:28px" class="reveal"><a class="btn" href="/support/">Support centre &amp; FAQ {I["arrow"]}</a></div>
  </div>
</section>

<section class="section" id="legal">
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow reveal"><span class="idx">04</span> / Legal</span>
      <h2 class="reveal">Transparent by <span class="serif">default.</span></h2>
      <p class="lead reveal" data-d="1">Privacy policies and terms for every app, written in plain language.</p>
    </div>
    {docs_table()}
  </div>
</section>

<script defer src="/assets/live.js"></script>
<script defer src="/assets/airknot-demo.js"></script>
<section class="wrap">
  <div class="card band reveal">
    <div class="grid-lines" aria-hidden="true"></div><div class="band__glow" aria-hidden="true"></div>
    <span class="eyebrow"><span class="dot"></span>Open for ideas</span>
    <h2>Have an idea for the next <span class="serif grad">great tool?</span></h2>
    <p class="lead">Feature requests from real users shape every release. If something would make your flying — or your day — easier, I would love to hear about it.</p>
    <div class="hero__cta"><a class="btn btn--primary" href="mailto:{DEV_EMAIL}">{I["mail"]} Write to me</a><a class="btn" href="{KOFI}" target="_blank" rel="noopener">Support my work</a></div>
  </div>
</section>
'''
    s += foot()
    write("/", s)

def support_cards():
    out = '<div class="support-grid">'
    for i,k in enumerate(ORDER):
        a = APPS[k]
        out += f'''<div class="card contact {a["tint"]} reveal" data-d="{i}">
  <div class="app__top"><div class="app-icon">{I[k]}</div><h3>{a["name"]}</h3></div>
  <div class="mail">{a["email"]}</div>
  <a class="btn btn--sm" href="mailto:{a["email"]}?subject={a["name"]}%20support">{I["mail"]} Email support</a>
</div>'''
    out += f'''<div class="card contact t-oss reveal" data-d="2">
  <div class="app__top"><div class="app-icon">{I["mail"]}</div><h3>General</h3></div>
  <div class="mail">{DEV_EMAIL}</div>
  <a class="btn btn--sm" href="mailto:{DEV_EMAIL}">{I["mail"]} Get in touch</a>
</div>'''
    return out + '</div>'

def source_date(src):
    """'Last updated' date of a document maintained elsewhere, as (short, ISO), read from its own text."""
    raw = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), src), encoding="utf-8").read()
    d, month, y = re.search(r"Last updated:\s*(\d{1,2}) (\w+) (\d{4})", raw).groups()
    months = ["January","February","March","April","May","June","July","August","September","October","November","December"]
    return f"{int(d)} {month[:3]} {y}", f"{y}-{months.index(month)+1:02d}-{int(d):02d}"

def hand_date(rel):
    """'Last updated' date of a page that is edited by hand in the repository, not generated here."""
    raw = open(os.path.join(ROOT, rel), encoding="utf-8").read()
    d, month, y = re.search(r"Last updated (\d{1,2}) (\w+) (\d{4})", raw).groups()
    months = ["January","February","March","April","May","June","July","August","September","October","November","December"]
    return f"{int(d)} {month[:3]} {y}", f"{y}-{months.index(month)+1:02d}-{int(d):02d}"

NAVCALC_POLICY = "content/navcalc-privacy.html"
DOCS = [
  ("Privacy Policy","NavCalc","/privacy/navcalc/",*source_date(NAVCALC_POLICY)),
  ("Privacy Policy","Pilotiq","/privacy/pilotiq/","25 Dec 2026","2026-12-25"),
  ("Terms of Service","Pilotiq","/terms/pilotiq/","25 Dec 2026","2026-12-25"),
  ("Privacy Policy","Airknot","/privacy/airknot/","26 Dec 2026","2026-12-26"),
  ("Terms of Service","Airknot","/terms/airknot/","26 Dec 2026","2026-12-26"),
]
def docs_table():
    out = '<div class="docs reveal">'
    for t,a,h,upd,_ in DOCS:
        out += f'<a class="doc" href="{h}"><span class="doc__t">{t}</span><span class="doc__m">{a}</span><span class="doc__m">Updated {upd}</span><span class="doc__arrow">{I["arrow"]}</span></a>'
    return out + '</div>'

GENERAL_FAQ = [
 ("How do I report a bug?","Email the support address of the app with a short description, the steps to reproduce it, your device model, OS version and app version. Screenshots help a lot."),
 ("How do I manage or cancel a subscription?","Subscriptions are billed by Apple or Google. iPhone/iPad: Settings → your name → Subscriptions. Android: Google Play → Profile → Payments &amp; subscriptions → Subscriptions. Cancel at least 24 hours before renewal to avoid the next charge."),
 ("How do I restore a purchase?","Make sure you are signed in with the same Apple ID or Google account used for the purchase, then use “Restore purchases” inside the app."),
 ("How do I request a refund?","Refunds are processed by the store: <a href=\"https://reportaproblem.apple.com\" target=\"_blank\" rel=\"noopener\">reportaproblem.apple.com</a> for the App Store, or your order history in Google Play."),
 ("How do I delete my data?","The apps do not require an account and keep your data on your device. Deleting the app removes it. To delete any correspondence you have sent to support, email the app’s support address with the subject “Data deletion” — it will be removed within 30 days. Each app’s privacy policy lists anything else that can be deleted on request."),
 ("How quickly will I get an answer?","Usually within a few business days. Messages are answered in English, Polish or Russian."),
]

def faq_html(items, title="Frequently asked", tag="h3"):
    q = "".join(f'<details><summary>{a}</summary><div class="ans"><p>{b}</p></div></details>' for a,b in items)
    return f'<div class="faq reveal"><div><span class="eyebrow">FAQ</span><{tag} class="faq__t">{title}</{tag}></div><div>{q}</div></div>'

def simple_hero(crumb, eyebrow, h1, lead):
    return f'''<section class="page-hero">
  <div class="grid-bg" aria-hidden="true"></div>
  <div class="wrap">
    <div class="crumbs rise"><a href="/">Home</a><span>/</span><span>{crumb}</span></div>
    <div class="app-hero"><div>
      <span class="eyebrow rise" data-d="1"><span class="dot"></span>{eyebrow}</span>
      <h1 class="rise" data-d="1">{h1}</h1>
      <p class="lead rise" data-d="2">{lead}</p>
    </div></div>
  </div>
</section>
'''

def page_support():
    s = head("Support — Anton Antonchik", "Get help with NavCalc and Pilotiq: contact support, manage subscriptions, restore purchases and delete your data.", "/support/")
    s += simple_hero("Support", "Support centre", 'How can I <span class="serif grad">help?</span>', "Choose your app below to reach its support inbox directly. Most questions about purchases and data are answered in the FAQ.")
    s += f'<section class="section" style="padding-top:64px"><div class="wrap"><h2 class="sr-only">Contact support</h2>{support_cards()}{faq_html(GENERAL_FAQ, tag="h2")}</div></section>\n'
    s += foot()
    write("/support/", s)

def page_legal():
    s = head("Legal — Anton Antonchik", "Privacy policies and terms of service for NavCalc and Pilotiq.", "/legal/")
    s += simple_hero("Legal", "Documents", 'Legal &amp; <span class="serif grad">privacy.</span>', "Everything you need to know about how the apps work with your data, and the terms that apply to them.")
    s += f'<section class="section" style="padding-top:64px"><div class="wrap">{docs_table()}</div></section>\n'
    s += foot()
    write("/legal/", s)

def page_app(k):
    a = APPS[k]
    has_demo = k == "flightlines"
    s = head(f'{a["name"]} — {a["tagline"]}', a["short"], a["page"], a["tint"])
    feats = "".join(f'<article class="card feature reveal" data-d="{i%3}"><span class="n">{i+1:02d}</span><h3>{t}</h3><p>{d}</p></article>' for i,(t,d) in enumerate(a["features"]))
    soon = soon_row = a.get("status") == "soon"
    stores = stores_html(a) or (f'<div class="meta-row"><span class="tag"><i></i>Coming soon · {a["platforms"].replace(" · ", " and ")}</span></div>' if soon else f'<div class="meta-row"><span class="tag"><i></i>Available on {a["platforms"]}</span></div>')
    if a.get("store_note"):
        stores += f'<div class="meta-row" style="margin-top:12px"><span class="tag"><i></i>{a["store_note"]}</span></div>'
    legal_dd = " · ".join(f'<a href="{h}">{t}</a>' for t,h in a["legal"])
    cat = a["category"].replace("&","&amp;")
    sw, sh = a.get("shot_size", (540, 960))
    shots = "".join(f'<figure class="phone phone--{a["shot_style"]}"><div class="phone__f"><img src="/assets/shots/{k}-{a.get("shot_tag","2026")}-{i+1}.webp" alt="{a["name"]} screenshot — {alt}" width="{sw}" height="{sh}" loading="lazy" decoding="async"></div><figcaption>{cap}</figcaption></figure>' for i,(cap,alt) in enumerate(a.get("shots", [])))
    shots_section = f'''<section class="section">
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow reveal"><span class="idx">{"02" if has_demo else "01"}</span> / Inside the app</span>
      <h2 class="reveal">Clear screens, <span class="serif">zero clutter.</span></h2>
      <p class="lead reveal" data-d="1">Screenshots from the App Store listing of the current version.</p>
    </div>
  </div>
  <div class="shots reveal" tabindex="0" role="region" aria-label="{a["name"]} screenshots">{shots}</div>
</section>

''' if shots else ""
    n0 = 1 + (1 if shots else 0) + (1 if has_demo else 0)
    n_feat, n_sup = "%02d" % n0, "%02d" % (n0 + 1)
    demo_section = f'''<section class="section">
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow reveal"><span class="idx">01</span> / Try it</span>
      <h2 class="reveal">Clear a tiny sky. <span class="serif">Tap a plane.</span></h2>
      <p class="lead reveal" data-d="1">Ten planes and one rule: a plane can only leave if nothing is in its way. Find the right order, and watch your attempts.</p>
    </div>
    <div class="akd-stage reveal">{AKD}</div>
  </div>
</section>
<script defer src="/assets/airknot-demo.js"></script>

''' if has_demo else ""
    rate = "".join(f'<a class="btn{" btn--primary" if i == 0 else ""}" href="{h}" target="_blank" rel="noopener">{t}{" " + I["arrow"] if i == 0 else ""}</a>' for i,(t,h) in enumerate(a.get("review", [])))
    if soon:
        band = f'''<span class="eyebrow"><span class="dot"></span>Coming soon</span>
    <h2>Made by a pilot who builds <span class="serif grad">aviation apps.</span></h2>
    <p class="lead">{a["name"]} is in final testing. It comes from the developer of NavCalc and Pilotiq. Questions, ideas or want to test it early? Write to me.</p>
    <div class="hero__cta"><a class="btn btn--primary" href="mailto:{a["email"]}?subject={a["name"]}">{I["mail"]} Write to me</a><a class="btn" href="/#apps">Other apps</a></div>'''
    else:
        band = f'''<span class="eyebrow"><span class="dot"></span>Enjoying {a["name"]}?</span>
    <h2>A short review helps <span class="serif grad">more than you think.</span></h2>
    <p class="lead">Ratings in {a["store_names"]} help other people discover the app — and keep an independent developer going.</p>
    <div class="hero__cta">{rate}<a class="btn" href="{KOFI}" target="_blank" rel="noopener">Support my work</a></div>'''
    s += f'''<section class="page-hero">
  <div class="grid-bg" aria-hidden="true"></div>
  <div class="wrap">
    <div class="crumbs rise"><a href="/">Home</a><span>/</span><a href="/#apps">Apps</a><span>/</span><span>{a["name"]}</span></div>
    <div class="app-hero">
      <div>
        <div class="app-icon app-icon--lg rise" data-d="1">{I[k]}</div>
        <h1 class="rise" data-d="1">{a["name"]}</h1>
        <p class="lead rise" data-d="2" style="font-size:clamp(19px,2vw,23px);color:var(--text);margin:0 0 12px">{a["tagline"]}</p>
        <p class="lead rise" data-d="2" style="margin:0">{a["short"]}</p>
        <div class="rise" data-d="3" style="margin-top:30px">{stores}</div>
      </div>
      <div class="card spec rise" data-d="4">
        <dl>
          <dt>Category</dt><dd>{cat}</dd>
          <dt>Platforms</dt><dd>{a["platforms"]}</dd>{'<dt>Status</dt><dd>Coming soon</dd>' if soon_row else ('<dt>Available on</dt><dd>' + a["status_row"] + '</dd>' if a.get("status_row") else '')}
          <dt>Developer</dt><dd>Anton Antonchik</dd>
          <dt>Support</dt><dd><a href="mailto:{a["email"]}">{a["email"]}</a></dd>
          <dt>Legal</dt><dd>{legal_dd}</dd>
        </dl>
      </div>
    </div>
  </div>
</section>

{demo_section}{shots_section}<section class="section">
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow reveal"><span class="idx">{n_feat}</span> / Features</span>
      <h2 class="reveal">Everything you need. <span class="serif">Nothing you don’t.</span></h2>
    </div>
    <div class="features">{feats}</div>
  </div>
</section>

<section class="section" id="support">
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow reveal"><span class="idx">{n_sup}</span> / Support</span>
      <h2 class="reveal">Need a hand with <span class="serif">{a["name"]}?</span></h2>
      <p class="lead reveal" data-d="1">Write to the support inbox below — include your device, OS and app version if you are reporting a problem.</p>
    </div>
    <div class="split">
      <div class="card panel reveal">
        <span class="eyebrow">Email support</span>
        <div class="mail-big">{a["email"]}</div>
        <p>Answered personally, usually within a few business days.</p>
        <div><a class="btn btn--primary" href="mailto:{a["email"]}?subject={a["name"]}%20support">Write to support {I["arrow"]}</a></div>
      </div>
      <div class="card panel reveal" data-d="1">
        <span class="eyebrow">Documents</span>
        <h3>Privacy &amp; terms</h3>
        <p>How {a["name"]} handles your data and the conditions that apply to its use.</p>
        <div class="app__links">{chips(a, overview=False, support=False)}</div>
      </div>
    </div>
    {faq_html(a["faq"] + GENERAL_FAQ[:1], "Questions about " + a["name"])}
  </div>
</section>

<section class="wrap">
  <div class="card band {a["tint"]} reveal">
    <div class="grid-lines" aria-hidden="true"></div><div class="band__glow" aria-hidden="true"></div>
    {band}
  </div>
</section>
'''
    s += foot()
    write(a["page"], s)

# ---------------------------------------------------------------- legal docs
def legal_page(path, title, app, sections, intro, body_cls, updated=None, effective=None):
    toc = "".join(f'<li><a href="#s{i+1}">{t}</a></li>' for i,(t,_) in enumerate(sections))
    body = "".join(f'<h2 id="s{i+1}"><span class="n">{i+1:02d}</span>{t}</h2>{c}' for i,(t,c) in enumerate(sections))
    s = head(f"{title} — {app}", f"{title} for the {app} mobile application by Anton Antonchik.", path, body_cls)
    s += f'''<section class="page-hero">
  <div class="grid-bg" aria-hidden="true"></div>
  <div class="wrap">
    <div class="crumbs rise"><a href="/">Home</a><span>/</span><a href="/legal/">Legal</a><span>/</span><span>{app}</span></div>
    <div style="margin-top:36px"><span class="eyebrow rise" data-d="1"><span class="dot"></span>{app}</span></div>
    <h1 class="rise" data-d="1" style="font-size:clamp(44px,7vw,92px);letter-spacing:-.05em;margin:22px 0 0">{title}</h1>
    <div class="meta-row rise" data-d="2"><span class="tag">Effective {effective or UPDATED}</span><span class="tag">Last updated {updated or UPDATED}</span></div>
    <div class="doc-layout">
      <aside class="toc"><details open><summary>Contents</summary><ol>{toc}</ol></details></aside>
      <article class="prose">
        {f'<div class="callout">{intro}</div>' if intro else ""}
        {body}
      </article>
    </div>
  </div>
</section>
'''
    s += foot()
    write(path, s)

def legal_from_file(path, src, app, body_cls):
    """Publish a legal document that is maintained elsewhere, inside the site layout.

    The text is taken verbatim from `src` (a self-contained HTML page): its <title>, description,
    <h1>, the "meta" line and everything after it. Only ids are added to the <h2> headings, for the
    contents list. Do not edit the wording here: update the source file instead.
    """
    raw = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), src), encoding="utf-8").read()
    title = re.search(r"<title>(.*?)</title>", raw, re.S).group(1).strip()
    desc = re.search(r'<meta name="description" content="(.*?)">', raw, re.S).group(1).strip()
    main = re.search(r"<main>(.*?)</main>", raw, re.S).group(1)
    h1 = re.search(r"<h1>(.*?)</h1>", main, re.S).group(1).strip()
    meta = re.search(r'<p class="meta">(.*?)</p>', main, re.S)
    body = main[meta.end():].strip()
    titles = []
    def add_id(m):
        titles.append(m.group(1).strip())
        return f'<h2 id="s{len(titles)}">{m.group(1)}</h2>'
    body = re.sub(r"<h2>(.*?)</h2>", add_id, body, flags=re.S)
    toc = "".join(f'<li><a href="#s{i+1}">{t}</a></li>' for i, t in enumerate(titles))
    s = head(title, desc, path, body_cls)
    s += f'''<section class="page-hero">
  <div class="grid-bg" aria-hidden="true"></div>
  <div class="wrap">
    <div class="crumbs rise"><a href="/">Home</a><span>/</span><a href="/legal/">Legal</a><span>/</span><span>{app}</span></div>
    <div style="margin-top:36px"><span class="eyebrow rise" data-d="1"><span class="dot"></span>{app}</span></div>
    <h1 class="rise" data-d="1" style="font-size:clamp(40px,6.4vw,84px);letter-spacing:-.05em;margin:22px 0 0">{h1}</h1>
    <div class="meta-row rise" data-d="2"><span class="tag">{meta.group(1).strip()}</span></div>
    <div class="doc-layout">
      <aside class="toc"><details open><summary>Contents</summary><ol>{toc}</ol></details></aside>
      <article class="prose prose--plain">
{body}
      </article>
    </div>
  </div>
</section>
'''
    s += foot()
    write(path, s)

STORE_NAME = {"apple": "Apple App Store", "play": "Google Play", "huawei": "Huawei AppGallery"}
STORE_POLICY = {"apple": '<a href="https://www.apple.com/legal/privacy/" target="_blank" rel="noopener">Apple</a>',
                "play": '<a href="https://policies.google.com/privacy" target="_blank" rel="noopener">Google</a>',
                "huawei": '<a href="https://consumer.huawei.com/en/privacy/privacy-policy/" target="_blank" rel="noopener">Huawei</a>'}

def privacy_pilotiq():
    """Pilotiq privacy policy. Facts for 2.0 come from the app repository (tag v2.0.0):
    RevenueCat is the only third-party SDK; no Firebase, no analytics, no crash reporting, no ads."""
    a = APPS["pilotiq"]; n = a["name"]; e = a["email"]
    icons = [st[0] for st in a["stores"]]
    third = [
      (" / ".join(STORE_NAME[i] for i in icons), "Distribution of the App and payment for purchases and subscriptions. The stores may provide aggregated, anonymous download and crash statistics.", " · ".join(STORE_POLICY[i] for i in icons)),
      ("RevenueCat (RevenueCat, Inc.)", "Checking and restoring purchases: purchase history, an anonymous user identifier and the technical details listed above.", "<a href=\"https://www.revenuecat.com/privacy\" target=\"_blank\" rel=\"noopener\">RevenueCat</a>"),
      ("Google Firebase (Analytics, Crashlytics) — versions before 2.0 only", "Anonymous usage statistics and crash reports that helped improve stability.", "<a href=\"https://firebase.google.com/support/privacy\" target=\"_blank\" rel=\"noopener\">Firebase</a>"),
    ]
    rows = "".join(f"<tr><td><strong>{t}</strong></td><td>{p}</td><td>{l}</td></tr>" for t,p,l in third)
    sections = [
      ("Who we are", f"<p>{n} (the “App”) is developed and published by <strong>Anton Antonchik</strong>, an independent developer based in Switzerland (“I”, “we”, “us”). I am the controller of any personal data processed in connection with the App. You can reach me at any time at <a href=\"mailto:{e}\">{e}</a>.</p>"),
      ("Summary", "<ul><li>The App does <strong>not</strong> require an account and does not ask for your name, email address or phone number.</li><li>Your study progress and settings are stored <strong>only on your device</strong>.</li><li>Purchases are paid through the App Store or Google Play and checked through RevenueCat. I never receive your payment card details.</li><li>From version 2.0 the App contains <strong>no advertising and no analytics</strong>.</li><li>I do <strong>not</strong> sell your personal data.</li></ul>"),
      ("Information we process", "<h3>Data stored on your device</h3><p>Your study progress, settings and other content you create in the App are stored locally on your device and are not transmitted to me.</p><h3>Versions before 2.0</h3><p>Versions of the App before 2.0 may have collected anonymous diagnostic information through Google Firebase (Analytics, Crashlytics): device model, operating system version, app version, crash logs and general usage events. This information does not identify you personally. From version 2.0 the App contains no analytics, no crash reporting and no advertising.</p><h3>Support correspondence</h3><p>If you email me, I receive your email address and the contents of your message. I use them only to answer you.</p>"),
      ("In-app purchases", f"<p>We use RevenueCat (RevenueCat, Inc.) to handle purchases. It processes your purchase history and an anonymous user identifier to check whether your Premium plan is active. We do not sell this data or use it for advertising. Your study progress is stored only on your device. To request deletion of your data, write to <a href=\"mailto:{e}\">{e}</a>.</p><p>To talk to the stores, RevenueCat also receives technical details: the app version, the operating system and its version, the device’s language, your IP address and the country of your store account. The payment itself is handled by the App Store or Google Play under their own privacy policies.</p>"),
      ("How and why we use data", "<ul><li>To provide the App and its features (performance of a contract).</li><li>To unlock and restore the Premium plan you have purchased (performance of a contract).</li><li>To reply to your support requests (legitimate interest).</li><li>In versions before 2.0: to diagnose crashes and improve the App (legitimate interest).</li></ul>"),
      ("Third-party services", f"<p>The App relies on the following providers, each acting under its own privacy policy.</p><div class=\"table-scroll\"><table><thead><tr><th>Service</th><th>Purpose</th><th>Policy</th></tr></thead><tbody>{rows}</tbody></table></div>"),
      ("Data retention", "<p>Data stored on your device remains there until you delete it or uninstall the App. Purchase data held by RevenueCat is kept until you ask for its deletion or it is no longer needed to provide the Premium plan. Diagnostic data from versions before 2.0 is retained by Firebase for the periods set out in its policy (typically up to 90 days for crash reports). Support emails are kept for as long as needed to resolve your request and then deleted.</p>"),
      ("Your rights", f"<p>Depending on where you live (including under the Swiss Federal Act on Data Protection (FADP), the EU/UK GDPR and the CCPA), you may have the right to access, correct, delete or export your personal data, to object to or restrict processing, and to withdraw consent at any time. To exercise these rights, email <a href=\"mailto:{e}\">{e}</a>. You also have the right to lodge a complaint with your local data protection authority; in Switzerland this is the Federal Data Protection and Information Commissioner (FDPIC).</p>"),
      ("Deleting your data", f"<ul><li><strong>In-app data:</strong> uninstall the App — all locally stored data, including your study progress, is removed.</li><li><strong>Purchase data:</strong> write to <a href=\"mailto:{e}?subject=Data%20deletion\">{e}</a> to have the data held by RevenueCat deleted. The purchase itself stays with your store account and can be restored.</li><li><strong>Support emails:</strong> write to <a href=\"mailto:{e}?subject=Data%20deletion\">{e}</a> with the subject “Data deletion”. Your correspondence will be deleted within 30 days.</li></ul>"),
      ("Children", "<p>The App is not directed to children under 13 (or the equivalent minimum age in your country), and I do not knowingly collect personal data from children. If you believe a child has provided personal data, please get in touch and it will be deleted.</p>"),
      ("Security", "<p>I use reasonable technical and organisational measures to protect information. Data handled by third-party providers is protected by their own security programmes. No method of transmission or storage is completely secure, however.</p>"),
      ("International transfers", "<p>Third-party providers may process data on servers outside your country, including in the United States. Such transfers rely on appropriate safeguards such as the European Commission’s Standard Contractual Clauses.</p>"),
      ("Changes to this policy", "<p>This policy may be updated from time to time. The “Last updated” date at the top of this page shows when it was last revised. Material changes will be highlighted in the App or on this page.</p>"),
      ("Contact", f"<p>Questions about this policy or your data: <a href=\"mailto:{e}\">{e}</a>.<br>Developer: Anton Antonchik · <a href=\"{SITE}\">{SITE.replace('https://','')}</a></p>"),
    ]
    intro = f"<strong>In short:</strong> {n} works without an account and keeps your study progress on your device. Purchases are checked through RevenueCat. From version 2.0 there is no advertising and no analytics. This page explains the details."
    legal_page("/privacy/pilotiq/", "Privacy Policy", n, sections, intro, a["tint"], updated="25 December 2026")

def terms_pilotiq():
    e = APPS["pilotiq"]["email"]
    sections = [
      ("Agreement", "<p>This Terms of Service Agreement (“Agreement”) is between you (“User” or “you”) and <strong>Anton Antonchik</strong>, the developer of the Pilotiq mobile application (“Pilotiq”, “we”, “our” or “us”; the “App”) for iOS and Android. By downloading or using the App, you agree to be bound by this Agreement. If you do not agree, do not use the App.</p><p>If you obtained the App from the Apple App Store, this Agreement supplements Apple’s <a href=\"https://www.apple.com/legal/internet-services/itunes/dev/stdeula/\" target=\"_blank\" rel=\"noopener\">Licensed Application End User License Agreement</a>.</p>"),
      ("Use of the App", "<p>We grant you a limited, non-exclusive, non-transferable, revocable licence to use the App for your personal, non-commercial use. You may not modify, copy, distribute, transmit, display, perform, reproduce, publish, license, create derivative works from, transfer or sell any information, software, products or services obtained from the App.</p>"),
      ("Educational purpose and independence", "<p>The App is a study aid for the theory examinations for Polish pilot licences held by ULC, the Civil Aviation Authority of Poland. It is an independent product: it is not affiliated with, endorsed by or sponsored by ULC or EASA.</p><p>The examination questions in the App come from the sample examination questions published by ULC (“Przykładowe pytania egzaminacyjne”, page dated 1 August 2024).</p><p>The App and its study materials do not replace training at an approved or declared training organisation (ATO or DTO), official ULC materials, instruction by a certified flight instructor or the regulations currently in force. Readiness indicators in the App are approximate. Passing practice tests does not guarantee passing the official examination.</p>"),
      ("Free and Premium features", "<p>The App can be used free of charge with the following limits: 30 answers per day in practice, 1 exam simulation per subject, a free sample of explanations (5 per topic) and the first section of each study-notes topic.</p><p>Premium removes these limits and adds My mistakes, spaced repetition, detailed readiness per subject, explanations and study notes in all nine subjects. Study materials are available in Polish only.</p><p>What is included in the free version and in Premium may change between versions; the App shows what is currently included.</p>"),
      ("Premium plans and payment", "<p>Premium can be bought in three ways:</p><ul><li><strong>1-month subscription</strong> — renews automatically every month.</li><li><strong>3-month subscription</strong> — renews automatically every three months, with a 3-day free trial for eligible new subscribers.</li><li><strong>Lifetime</strong> — a one-time purchase with no renewal, which gives Premium for the life of the App on the store account used for the purchase.</li></ul><p>Payment is charged to your Apple ID or Google Play account at confirmation of purchase. By purchasing a subscription, you authorise the store to charge the subscription fee and any applicable taxes on a recurring basis until you cancel. Prices are shown in the App and in the stores before purchase and may vary by country. If the price of a subscription changes, you will be notified in advance and may cancel.</p>"),
      ("Free trial", "<p>A free trial turns into a paid subscription unless you cancel before the trial ends. Any unused part of a free trial is forfeited when you purchase a subscription.</p>"),
      ("Auto-renewal and cancellation", "<p>Subscriptions renew automatically for the same period at the price shown unless cancelled at least 24 hours before the end of the current period. Your account is charged for renewal within 24 hours before the end of the current period. You can manage and cancel subscriptions in your Apple ID subscription settings (App Store) or in Google Play → Subscriptions.</p><p>The App may send a reminder on your device before a subscription renews: 36 hours before a free trial ends and 3 days before a paid renewal. You can turn these reminders off in Profile. The reminders are a convenience only; the dates shown in your store account apply.</p>"),
      ("Restoring purchases", "<p>If you reinstall the App or change your device, use “Restore purchases” in the App — in Profile or on the Premium purchase screen — while signed in to the store account used for the purchase.</p>"),
      ("Refunds", "<p>Payments are processed by Apple or Google, and refunds are governed by their policies. You can request a refund at <a href=\"https://reportaproblem.apple.com\" target=\"_blank\" rel=\"noopener\">reportaproblem.apple.com</a> or via your Google Play order history.</p>"),
      ("Privacy", "<p>Your use of the App is also governed by the <a href=\"/privacy/pilotiq/\">Pilotiq Privacy Policy</a>, which is incorporated into this Agreement by reference.</p>"),
      ("Intellectual property", "<p>The App, its design, explanations, study notes and other original content, and all related intellectual property rights, are owned by us or our licensors. The sample examination questions published by ULC remain subject to the rights of their publisher. You may not use any trademarks, logos or other proprietary designations without our prior written consent.</p>"),
      ("Disclaimer of warranties", "<p>The App is provided “as is” and “as available”, without warranties of any kind, whether express or implied. We do not warrant that the App or its content will be error-free, complete or uninterrupted, or that defects will be corrected.</p>"),
      ("Limitation of liability", "<p>To the maximum extent permitted by law, we shall not be liable for any indirect, incidental, special, punitive or consequential damages arising out of or in connection with this Agreement or the use of the App, even if advised of the possibility of such damages. Nothing in this Agreement limits liability that cannot be limited under applicable consumer law.</p>"),
      ("Governing law", "<p>This Agreement is governed by the substantive laws of Switzerland, without regard to conflict-of-law principles. If you are a consumer, you also benefit from any mandatory provisions of the law of your country of residence.</p>"),
      ("Changes and termination", "<p>We may modify this Agreement at any time; material changes will be announced in the App or on this page, and continued use after the changes take effect constitutes acceptance. We may suspend or terminate your access to the App if you breach this Agreement.</p>"),
      ("Entire agreement", "<p>This Agreement, together with the Privacy Policy and the applicable store terms, constitutes the entire agreement between you and us regarding the App and supersedes all prior communications and proposals.</p>"),
      ("Contact", f"<p>Questions about these terms: <a href=\"mailto:{e}\">{e}</a>.</p>"),
    ]
    intro = "<strong>In short:</strong> Pilotiq is an independent study aid, not affiliated with ULC or EASA. Premium is available as a 1-month or 3-month auto-renewing subscription, or as a one-time Lifetime purchase. Subscriptions are managed — and cancelled — in your App Store or Google Play account."
    legal_page("/terms/pilotiq/", "Terms of Service", "Pilotiq", sections, intro, "t-pilotiq", updated="25 December 2026")

AIRKNOT_11_DATE = "26 December 2026"   # replace with the real date on the day the 1.1 documents go live

def privacy_airknot():
    e = APPS["flightlines"]["email"]
    intro = "Airknot (“the game”) is made by Anton Antonchik, an independent developer based in Switzerland (“we”), who is responsible for the data described here. This policy explains what data the game handles."
    sections = [
      ("What stays on your device", "<p>Your progress, stars, medals, boosters, settings and daily streak are stored on your device. We do not receive this data, except what you choose to send us as described below.</p>"),
      ("Your own cloud", "<p>On iPhone and iPad a copy of your progress is kept in your own iCloud, if you are signed in to it, so that it reaches your other devices and survives a new installation. On Android the system’s own backup may keep a copy in your Google account. Only you, and Apple or Google as the keeper of your account, have access to these copies; we do not. You can turn this off or delete the copy in the settings of your device. Without a copy, deleting the game deletes your progress.</p><p>On iPhone and iPad, Game Center is off until you open it from the medals. Then your medals, the number of levels cleared, your longest chain and your time on the daily puzzle go to Apple under your player name there, and others can see them in the tables. We keep no copy. You can leave or hide yourself in the settings of Game Center.</p>"),
      ("Your opinion of a level", "<p>After the daily puzzle, and after levels from 21 on, you may tap one of three faces to say how you liked it. Only then does the game send us your answer together with the number of the level (or the date of the daily puzzle), how many times you started it, the time you took and the version of the game; our server adds the time it arrived. Without a network the answer waits on your device and is sent later. It holds no name, account or device identifier, and we cannot tell whose it is. As with any connection, your IP address reaches the server (Google Cloud, in Belgium); we do not store it. We keep the answers for up to three years and use them only to make better levels. If you tap nothing, nothing is sent.</p>"),
      ("Advertising", "<p>The game shows ads through Google AdMob. Buying No ads removes the full-screen ads between levels; ads you choose to watch for a reward stay. To show and measure ads, Google may collect and process: device identifiers (on iOS the IDFA, only if you allow it; on Android the advertising ID, which you can delete in the settings of your device), IP address, approximate location derived from it, device and app information, and ad interactions. In the EEA, the UK and Switzerland you are asked for consent first, and you can change your choice at any time in Settings → Privacy choices. On iOS the game asks for permission to track; if you decline, ads are not personalised.</p><p>Google’s policy: <a href=\"https://policies.google.com/technologies/ads\" target=\"_blank\" rel=\"noopener\">https://policies.google.com/technologies/ads</a></p>"),
      ("Purchases", "<p>In-app purchases are processed by Apple or Google. We receive no payment details.</p>"),
      ("Children", "<p>The game is not directed at children under 13. Ads are requested as general-audience content.</p>"),
      ("Links", "<p>Settings links to our other apps in the App Store or Google Play. Those stores have their own policies.</p>"),
      ("Contact", f"<p><a href=\"mailto:{e}\">{e}</a></p><p>“Report a problem” in Settings opens an email to this address in your own mail app. It contains the version of the game, the system of your phone and a short technical log. You see all of it, can delete any part, and nothing is sent unless you send the email.</p>"),
      ("Your rights", f"<p>The Swiss Federal Act on Data Protection (FADP) applies, and the GDPR if you are in the European Economic Area. You can ask us what data we hold about you, and have it corrected or deleted: write to <a href=\"mailto:{e}\">{e}</a>. The only data we hold about you are the emails you send us; the answers about levels cannot be traced to anyone, so we cannot find yours. For the data Google, Apple or your cloud keep, use the settings named above or write to them.</p><p>You can also complain to a data protection authority: in Switzerland the Federal Data Protection and Information Commissioner (FDPIC), <a href=\"https://www.edoeb.admin.ch/en\" target=\"_blank\" rel=\"noopener\">https://www.edoeb.admin.ch/en</a>, elsewhere the one of your country.</p>"),
      ("Changes", "<p>If this policy changes, the new version will be published at this address with a new date.</p>"),
    ]
    legal_page("/privacy/airknot/", "Privacy Policy", "Airknot", sections, intro, "t-flightlines", updated=AIRKNOT_11_DATE, effective=AIRKNOT_11_DATE)

def terms_flightlines():
    e = APPS["flightlines"]["email"]
    sections = [
      ("Agreement", "<p>This Terms of Service Agreement (“Agreement”) is between you (“User” or “you”) and <strong>Anton Antonchik</strong>, the developer of the Airknot: Air Traffic Puzzle mobile game (“Airknot”, “we”, “our” or “us”; the “Game”) for iOS and Android. By downloading or using the Game, you agree to be bound by this Agreement. If you do not agree, do not use the Game.</p><p>If you obtained the Game from the Apple App Store, this Agreement supplements Apple’s <a href=\"https://www.apple.com/legal/internet-services/itunes/dev/stdeula/\" target=\"_blank\" rel=\"noopener\">Licensed Application End User License Agreement</a>.</p>"),
      ("Use of the Game", "<p>We grant you a limited, non-exclusive, non-transferable, revocable licence to use the Game for your personal, non-commercial entertainment. You may not modify, copy, distribute, reverse engineer, create derivative works from, transfer or sell the Game or any part of it.</p>"),
      ("A puzzle game, not training", "<p>Airknot is a puzzle game made for entertainment. It is not air traffic control training and must not be used for real flight, flight planning or air traffic control operations. The radio calls are stylised, and the airport layouts are simplified and based on OurAirports data.</p>"),
      ("Advertising", "<p>The Game is free and shows advertising through Google AdMob. Rewarded videos are shown only when you choose to watch one, for an extra booster, an extra attempt or a double daily reward. Ads between levels are shown after a cleared level. The content of ads is provided by third parties and we do not control it. How advertising uses your data, and how to change your consent, is described in the <a href=\"/privacy/airknot/\">Privacy Policy</a>.</p>"),
      ("Purchases", "<p>All purchases in the Game are optional, and every level can be cleared without them. Each is a one-time payment; none is a subscription.</p><p>“No ads” (“Remove ads” in the Shop) removes the full-screen ads between levels, adds 10 hints and gives a fourth attempt on each level. Rewarded ads remain available if you choose to watch them. If you reinstall the Game or change your device, use “Restore purchases” in Settings while signed in to the store account used for the purchase.</p><p>“Flight bag”, “10 hints” and “5 spare attempts” are packs of boosters. They are used up as you play, have no money value and cannot be exchanged or transferred. They cannot be restored through the store: boosters you have not used are kept with your progress, on your device and in the copy your own cloud may hold.</p><p>The price is shown in the store before you buy and may vary by country. Payment is charged to your Apple Account or Google account at confirmation of purchase.</p>"),
      ("Refunds", "<p>Payments are processed by Apple or Google, and refunds are governed by their policies. You can request a refund at <a href=\"https://reportaproblem.apple.com\" target=\"_blank\" rel=\"noopener\">reportaproblem.apple.com</a> or via your Google Play order history.</p>"),
      ("Privacy", "<p>Your use of the Game is also governed by the <a href=\"/privacy/airknot/\">Airknot Privacy Policy</a>, which is incorporated into this Agreement by reference.</p>"),
      ("Intellectual property", "<p>The Game, its design, levels, sounds and other original content, and all related intellectual property rights, are owned by us or our licensors. Airport data is derived from OurAirports. You may not use any trademarks, logos or other proprietary designations without our prior written consent.</p>"),
      ("Disclaimer of warranties", "<p>The Game is provided “as is” and “as available”, without warranties of any kind, whether express or implied. We do not warrant that the Game will be error-free or uninterrupted, or that defects will be corrected.</p>"),
      ("Limitation of liability", "<p>To the maximum extent permitted by law, we shall not be liable for any indirect, incidental, special, punitive or consequential damages arising out of or in connection with this Agreement or the use of the Game, even if advised of the possibility of such damages. Nothing in this Agreement limits liability that cannot be limited under applicable consumer law.</p>"),
      ("Governing law", "<p>This Agreement is governed by the substantive laws of Switzerland, without regard to conflict-of-law principles. If you are a consumer, you also benefit from any mandatory provisions of the law of your country of residence.</p>"),
      ("Changes and termination", "<p>We may modify this Agreement at any time; material changes will be announced in the Game or on this page, and continued use after the changes take effect constitutes acceptance. We may suspend or terminate your access to the Game if you breach this Agreement.</p>"),
      ("Entire agreement", "<p>This Agreement, together with the Privacy Policy and the applicable store terms, constitutes the entire agreement between you and us regarding the Game and supersedes all prior communications and proposals.</p>"),
      ("Contact", f"<p>Questions about these terms: <a href=\"mailto:{e}\">{e}</a>.</p>"),
    ]
    intro = "<strong>In short:</strong> Airknot is a free puzzle game with ads. Optional purchases are paid once and never renew. The game is not air traffic control training."
    legal_page("/terms/airknot/", "Terms of Service", "Airknot", sections, intro, "t-flightlines", updated=AIRKNOT_11_DATE, effective=AIRKNOT_11_DATE)

def redirect(path, to):
    write(path, f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Redirecting…</title><link rel="canonical" href="{SITE}{to}"><meta http-equiv="refresh" content="0; url={to}"><meta name="robots" content="noindex"></head><body style="background:#f6f7fb;color:#0b1533;font-family:system-ui;padding:40px"><a href="{to}" style="color:#0a3492">Continue to {to}</a></body></html>\n')

def page_404():
    s = head("Page not found — Anton Antonchik", "This page does not exist.", "/404.html")
    s += f'''<section class="page-hero" style="min-height:70vh">
  <div class="grid-bg" aria-hidden="true"></div>
  <div class="wrap">
    <span class="eyebrow rise"><span class="dot" style="background:var(--crimson);box-shadow:0 0 0 4px rgba(220,16,56,.15)"></span>Error 404 · Off course</span>
    <h1 class="rise" data-d="1" style="font-size:clamp(56px,11vw,150px);letter-spacing:-.055em;margin:24px 0">Lost <span class="serif grad">signal.</span></h1>
    <p class="lead rise" data-d="2">The page you were looking for has moved or never existed. Let’s get you back on course.</p>
    <div class="hero__cta rise" data-d="3"><a class="btn btn--primary" href="/">Back to home {I["arrow"]}</a><a class="btn" href="/support/">Support</a></div>
  </div>
</section>
'''
    s += foot()
    write("/404.html", s)

page_index(); page_support(); page_legal()
for k in ORDER: page_app(k)
# NavCalc: the policy is maintained in the app repository (Antonchik/navcalcapp, web/privacy.html)
legal_from_file("/privacy/navcalc/", NAVCALC_POLICY, "NavCalc", "t-navcalc")
privacy_pilotiq()
privacy_airknot()
terms_pilotiq()
terms_flightlines()
redirect("/pilotiq_tos/", "/terms/pilotiq/")
page_404()

DOC_DATES = {h: iso for _,_,h,_,iso in DOCS}
DOC_DATES["/legal/"] = max(DOC_DATES.values())
urls = ["/","/support/","/legal/"] + [APPS[k]["page"] for k in ORDER] + ["/privacy/navcalc/","/privacy/pilotiq/","/terms/pilotiq/","/privacy/airknot/","/terms/airknot/"]
with open(os.path.join(ROOT,"sitemap.xml"),"w") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{DOC_DATES.get(u, SITE_LASTMOD)}</lastmod></url>\n" for u in urls) + "</urlset>\n")
with open(os.path.join(ROOT,"robots.txt"),"w") as f:
    f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
print("ok")
