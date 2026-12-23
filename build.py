#!/usr/bin/env python3
"""Builds the TEAM CareForce site.

src/<page>.html holds each page's main content. First line:
<!-- title: ... | desc: ... -->

Outputs:
  site/      Netlify-ready pages (<html data-live> so the form posts to Netlify Forms)
  preview/   Same pages for the private Claude preview (form doesn't post;
             index.html is a body fragment because the preview adds its own skeleton)

Placeholders: anything wrapped in class="tbd" is unconfirmed and shows a yellow
tag in the preview. Change PHONE/EMAIL/AREA below once confirmed.
"""
import pathlib, re

ROOT = pathlib.Path(__file__).parent
SRC, SITE, PREVIEW = ROOT / "src", ROOT / "site", ROOT / "preview"
PREVIEW.mkdir(exist_ok=True)

PHONE = "(864) 555-0100"        # PLACEHOLDER (555-01xx is a reserved fake number)
PHONE_TEL = "+18645550100"
EMAIL = "care@teamcareforce.com"  # PLACEHOLDER
AREA = "Greenville &amp; the Upstate"  # PLACEHOLDER

PAGES = [  # file, nav label
    ("index.html", "Home"),
    ("services.html", "Services"),
    ("our-team.html", "Our TEAM"),
    ("families.html", "For Families"),
    ("contact.html", "Contact"),
]

WING = ('<path d="M146 76C170 52 200 36 232 28C222 48 196 66 150 86Z" fill="{a}"/>'
        '<path d="M148 86C172 74 196 66 222 62C210 78 188 90 146 98Z" fill="{b}"/>'
        '<path d="M144 96C166 92 188 92 206 94C194 106 176 110 142 108Z" fill="{c}"/>')
HEART = '<path d="M120 128C120 128 84 104 84 80C84 66 94 57 105 57C112 57 117 61 120 66C123 61 128 57 135 57C146 57 156 66 156 80C156 104 120 128 120 128Z" fill="#C62834" stroke-width="3"/>'


def mark(stroke="#FBF8F5", a="#5E677C", b="#8F98AB", c="#B4BBC9", cls="mark", label=None):
    w = WING.format(a=a, b=b, c=c)
    aria = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return (f'<svg class="{cls}" viewBox="0 16 240 120" {aria}><g stroke="{stroke}" stroke-width="2.5" stroke-linejoin="round">'
            f'<g class="wing">{w}</g><g transform="translate(240 0) scale(-1 1)"><g class="wing">{w}</g></g><g class="heart">{HEART}</g></g></svg>')


MARK_LIGHT = mark()
MARK_DARK = mark(stroke="#1F2638", a="#F1F3F7", b="#C3C9D5", c="#8F98AB")

ICONS = {
    "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
    "home": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M12 17s-3-1.8-3-4a1.6 1.6 0 0 1 3-.8 1.6 1.6 0 0 1 3 .8c0 2.2-3 4-3 4z"/></svg>',
    "bath": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h16v3a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/><path d="M6 12V6a2 2 0 0 1 3.5-1.3"/><path d="M7 20l-1 2M17 20l1 2"/></svg>',
    "walk": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="13" cy="4" r="2"/><path d="M9 21l2.5-6.5L14 17v4M11.5 14.5L13 9l3 3h3M13 9l-4 2-1 3"/></svg>',
    "meal": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 13h18a9 9 0 0 1-18 0z"/><path d="M8 9c0-2 2-2 2-4M12 9c0-2 2-2 2-4"/></svg>',
    "pill": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="8" width="18" height="8" rx="4" transform="rotate(-35 12 12)"/><path d="M9.7 8.7l4.6 6.6"/></svg>',
    "chat": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>',
    "hospital": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21V5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v16M2 21h20M12 7v6M9 10h6M10 21v-4h4v4"/></svg>',
    "moon": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>',
    "broom": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18M5 21l2-8h10l2 8M12 13V3"/></svg>',
    "car": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 17h14v-5l-2-5H7l-2 5z"/><circle cx="8" cy="17" r="2"/><circle cx="16" cy="17" r="2"/></svg>',
    "cap": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/></svg>',
    "badge": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l7 3v5c0 5-3 8.5-7 10-4-1.5-7-5-7-10V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    "heart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 11c0 5.6-7 10-7 10z"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>',
}


def header(active):
    links = "".join(
        f'<a href="{f}"{" aria-current=\"page\"" if f == active else ""}>{label}</a>' for f, label in PAGES
    )
    mlinks = "".join(
        f'<li><a href="{f}"{" aria-current=\"page\"" if f == active else ""}>{label}</a></li>' for f, label in PAGES
    )
    half = len(PAGES) // 2 + 1
    left = "".join(f'<a href="{f}"{" aria-current=\"page\"" if f == active else ""}>{label}</a>' for f, label in PAGES[:half])
    right = "".join(f'<a href="{f}"{" aria-current=\"page\"" if f == active else ""}>{label}</a>' for f, label in PAGES[half:])
    return f"""<a class="skip" href="#main">Skip to content</a>
<div class="note-bar"><div class="wrap">{ICONS['heart']}<span>Every caregiver is an Ignite graduate, SC certified, and supervised by registered nurses 24/7</span></div></div>
<header class="site-header">
  <div class="wrap header-row">
    <nav class="nav nav-l" aria-label="Main">{left}{right}</nav>
    <a class="brand" href="index.html" aria-label="TEAM CareForce home">
      {MARK_LIGHT}
      <span class="brand-word"><span class="b-team">Team</span><span class="b-cf">CareForce</span></span>
    </a>
    <div class="header-cta">
      <a class="call-pill" href="tel:{PHONE_TEL}">{ICONS['phone']}<span><small>Call us</small><span class="tbd">{PHONE}</span></span></a>
      <button class="menu-btn" type="button" aria-expanded="false" aria-controls="mobile-nav" aria-label="Open menu">{ICONS['menu']}</button>
    </div>
  </div>
  <nav class="mobile-nav" id="mobile-nav" aria-label="Mobile" hidden>
    <div class="wrap"><ul>{mlinks}<li><a href="tel:{PHONE_TEL}">Call {PHONE}</a></li></ul></div>
  </nav>
</header>"""


FOOTER = f"""<section class="closer">
  <div class="wrap closer-card">
    <svg class="closer-wave" viewBox="0 0 1200 60" preserveAspectRatio="none" aria-hidden="true"><path d="M0 30 C 200 0 400 60 600 30 S 1000 0 1200 30" fill="none" stroke="currentColor" stroke-width="2"/></svg>
    <p class="script">We're here for you</p>
    <h2>Let's talk about care for someone you love.</h2>
    <p class="lede">Tell us what's going on. A member of our TEAM will listen, answer your questions and help you plan next steps, with no pressure.</p>
    <div class="actions center">
      <a class="btn btn-red btn-lg" href="tel:{PHONE_TEL}">{ICONS['phone']}Call <span class="tbd">{PHONE}</span></a>
      <a class="btn btn-soft btn-lg" href="contact.html">Request care online {ICONS['arrow']}</a>
    </div>
  </div>
</section>
<footer class="site-footer">
  <svg class="foot-curve" viewBox="0 0 1440 80" preserveAspectRatio="none" aria-hidden="true"><path d="M0 80 C 360 0 1080 0 1440 80 Z" fill="currentColor"/></svg>
  <div class="foot-inner">
    <div class="wrap">
      <div class="foot-brand">
        {MARK_DARK}
        <span class="brand-word"><span class="b-team">Team</span><span class="b-cf">CareForce</span></span>
        <p class="acro"><b>T</b>ogether · <b>E</b>mpowering · <b>A</b>dult · <b>M</b>ilestones</p>
      </div>
      <div class="foot-grid">
        <div><h3>Call or write</h3><p><a href="tel:{PHONE_TEL}"><span class="tbd">{PHONE}</span></a><br><a href="mailto:{EMAIL}"><span class="tbd">{EMAIL}</span></a></p></div>
        <div><h3>Where we care</h3><p><span class="tbd">{AREA}</span><br>RN on call 24 hours a day</p></div>
        <div><h3>Learn more</h3><p><a href="services.html">Services</a> · <a href="our-team.html">Our TEAM</a> · <a href="families.html">For families</a> · <a href="families.html#faq">Questions</a> · <a href="contact.html">Request care</a></p></div>
      </div>
      <div class="foot-base">
        <span>© <span data-year>2026</span> TEAM CareForce. Our caregivers train at <a href="https://www.ignitehealthcareinstitute.com/">Ignite Healthcare Institute</a>.</span>
        <span>Website by Amplify Marketing</span>
      </div>
    </div>
  </div>
</footer>
<div class="action-bar">
  <a class="btn btn-soft" href="tel:{PHONE_TEL}">{ICONS['phone']}Call</a>
  <a class="btn btn-red" href="contact.html">Request care {ICONS['arrow']}</a>
</div>"""

SCRIPT = """<script>
(function () {
  var btn = document.querySelector('.menu-btn'), nav = document.getElementById('mobile-nav');
  if (btn && nav) btn.addEventListener('click', function () {
    var open = nav.hidden; nav.hidden = !open; btn.setAttribute('aria-expanded', String(open));
    btn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  });
  document.querySelectorAll('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });
  var live = document.documentElement.hasAttribute('data-live');
  document.querySelectorAll('form.care-form').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      if (live) return; // Netlify Forms handles it on the real site
      e.preventDefault();
      var s = form.querySelector('.form-status');
      s.hidden = false;
      s.textContent = 'Preview only: on the live site this sends your request to the TEAM CareForce office.';
    });
  });
})();
</script>"""

HEAD = """<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta name="theme-color" content="#1F2638">
<link rel="icon" href="img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Dancing+Script:wght@600;700&family=Oswald:wght@500;600&family=Source+Sans+3:ital,wght@0,400;0,600;0,700;0,800;1,400&display=swap">
<link rel="stylesheet" href="styles.css">
<script>if (!matchMedia('(prefers-reduced-motion: reduce)').matches) document.documentElement.classList.add('fx');</script>
<script src="motion.js" defer onerror="document.documentElement.classList.remove('fx')"></script>"""

SCHEMA = """<script type="application/ld+json">{"@context":"https://schema.org","@type":"HomeHealthCareService","name":"TEAM CareForce","slogan":"Together Empowering Adult Milestones","areaServed":"South Carolina"}</script>"""


def build():
    (SITE / "img" / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 16 240 120">'
        + mark(stroke="#FFFFFF").split('aria-hidden="true">', 1)[1].replace("</svg>", "") + "</svg>"
    )
    for fname, _ in PAGES:
        raw = (SRC / fname).read_text()
        m = re.match(r"<!--\s*title:\s*(.*?)\s*\|\s*desc:\s*(.*?)\s*-->\n", raw)
        title, desc = m.group(1), m.group(2)
        body = raw[m.end():]
        for k, v in ICONS.items():
            body = body.replace("{{icon:%s}}" % k, v)
        body = (body.replace("{{phone}}", PHONE).replace("{{tel}}", PHONE_TEL)
                .replace("{{email}}", EMAIL).replace("{{area}}", AREA)
                .replace("{{mark}}", MARK_LIGHT).replace("{{mark-dark}}", MARK_DARK))
        foot = re.sub(r'<section class="closer">.*?</section>\n', '', FOOTER, flags=re.S) if fname == "contact.html" else FOOTER
        inner = f"{header(fname)}\n<main id=\"main\">\n{body}\n</main>\n{foot}\n{SCRIPT}"
        if fname == "index.html":
            inner = SCHEMA + "\n" + inner
        head = HEAD.format(title=title, desc=desc)
        full = lambda live: (
            f'<!doctype html>\n<html lang="en"{" data-live" if live else ""}>\n<head>\n{head}\n</head>\n<body>\n{inner}\n</body>\n</html>\n'
        )
        (SITE / fname).write_text(full(True))
        if fname == "index.html":
            (PREVIEW / fname).write_text(f"{head}\n{inner}\n")
        else:
            (PREVIEW / fname).write_text(full(False))
    print("built", len(PAGES), "pages")


if __name__ == "__main__":
    build()
