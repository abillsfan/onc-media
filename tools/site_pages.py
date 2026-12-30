"""Builds the extra pages of on-cards.com into the onc-website repo.

Usage:
    python3 tools/site_pages.py /home/claude/onc-website

Writes:
  hits/index.html                      - every hit from site/hits.json, newest first (+ resized photos)
  card-breaks/index.html               - "What is a card break?" guide
  team-breaks/index.html               - how ONC team breaks work
  random-breaks/index.html             - how ONC random team breaks work
  what-we-break/index.html             - product library hub (site/products.json)
  <product-slug>/index.html            - one page per product broken (site/products.json + hits)
  release-calendar/index.html          - upcoming releases (site/releases.json, refreshed weekly)
  blog/index.html + blog/<slug>/       - short posts from site/blog.json (only status "published"); see BLOG.md
  and the "Latest hits" strip + Whatnot stats badge on the homepage (between the LATEST HITS markers in index.html)
  and sitemap.xml (all pages).

To add a week's hits: append an entry to site/hits.json (photos under hits/<date>/), run this, commit and push onc-website.
Rules: only facts Carl gave or that are on Whatnot/eBay/the published checklist. No shipping/packaging talk.
"""
import html, json, os, sys, datetime
import re as _re
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = os.path.join(HERE, "..")
SITE = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/onc-website"
BASE = "https://on-cards.com"
V = "20261208tt"  # style.css version tag; bump when style.css changes
JS_V = "20261208tt"  # main.js version tag; bump when main.js changes
IMG_V = "20261024"  # logo/icon version tag; bump when the logo images change
WHATNOT = "https://www.whatnot.com/invite/outta_nowhere_cards"
FACEBOOK = "https://www.facebook.com/profile.php?id=61593196346193"
TIKTOK = "https://www.tiktok.com/@outta_nowhere_cards"
YOUTUBE = "https://www.youtube.com/@outta_nowhere_cards"
EBAY = "https://www.ebay.com/sch/i.html?_ssn=cwright181"
TODAY = datetime.date.today().isoformat()
e = html.escape
PRODUCT_URLS = {}  # product name -> "/slug/" (filled in main from site/products.json); links calendar rows to our product pages


def page(path, title, desc, crumbs, body, og_image="/images/og-image.jpg", extra_head=""):
    url = BASE + path
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + p} for i, (n, p) in enumerate(crumbs)]}
    crumb_html = " <span>›</span> ".join(
        (f'<a href="{p}">{e(n)}</a>' if i < len(crumbs) - 1 else f'<span aria-current="page">{e(n)}</span>')
        for i, (n, p) in enumerate(crumbs))
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:site_name" content="On-Cards.com">
  <meta property="og:image" content="{BASE}{og_image}">
  <meta property="og:url" content="{url}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#05070d">
  <link rel="icon" type="image/png" sizes="32x32" href="/images/icon-32.png?v={IMG_V}">
  <link rel="apple-touch-icon" href="/images/icon-180.png?v={IMG_V}">
  <link rel="preload" href="/assets/fonts/anton.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/barlow-400.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/style.css?v={V}">
  <script type="application/ld+json">{json.dumps(bc)}</script>{extra_head}
</head>
<body class="subpage">
  <header class="nav" id="top">
    <div class="wrap nav-inner">
      <a href="/" class="brand" aria-label="Outta Nowhere Cards home">
        <img src="/images/logo-112.png?v={IMG_V}" alt="Outta Nowhere Cards logo" width="56" height="56">
        <span>Outta Nowhere <em>Cards</em></span>
      </a>
      <button class="nav-toggle" aria-label="Open menu" aria-expanded="false"><span></span><span></span><span></span></button>
      <nav class="nav-links" aria-label="Main">
        <a href="/#ondeck">On Deck</a>
        <a href="/#ebay">eBay</a>
        <a href="/hits/">Hits</a>
        <a href="/release-calendar/">Releases</a>
        <a href="/card-breaks/">Breaks</a>
        <a href="/blog/">Blog</a>
        <a href="/#faq">FAQ</a>
        <a href="/sell-your-cards/">Sell Cards</a>
        <a class="btn btn-blue btn-sm nav-alerts" href="/alerts/"><span>Get Alerts</span></a>
        <a class="btn btn-whatnot btn-sm js-whatnot" href="{WHATNOT}" target="_blank" rel="noopener">Watch Live</a>
      </nav>
    </div>
  </header>
  <main>
    <section class="page-hero">
      <div class="wrap narrow">
        <nav class="crumbs" aria-label="Breadcrumb">{crumb_html}</nav>
{body}
  </main>
  <footer class="footer">
    <div class="wrap footer-inner">
      <div>
        <strong>Outta Nowhere Cards</strong> · On-Cards.com<br>
        <span class="handle">@outta_nowhere_cards</span> on Whatnot, Facebook, TikTok &amp; YouTube<br>
        <a href="mailto:info@on-cards.com">info@on-cards.com</a>
      </div>
      <nav class="footer-links" aria-label="More pages">
        <a href="/">Home</a> · <a href="/hits/">Hits</a> · <a href="/card-breaks/">What is a card break?</a> · <a href="/break-rules/">Break rules &amp; FAQ</a> ·
        <a href="/team-breaks/">Team breaks</a> · <a href="/random-breaks/">Random breaks</a> ·
        <a href="/what-we-break/">What we break</a> · <a href="/release-calendar/">Release calendar</a> ·
        <a href="/blog/">Blog</a> · <a href="/alerts/">Show alerts</a> · <a href="/sell-your-cards/">Sell your cards</a> · <a href="/privacy/">Privacy</a>
      </nav>
      <div class="fine">
        &copy; <span id="year">2026</span> Outta Nowhere Cards. All rights reserved.<br>
        Whatnot, Facebook, TikTok and YouTube are trademarks of their respective owners. ONC is an independent seller.
      </div>
    </div>
  </footer>
  <script src="/assets/main.js?v={JS_V}"></script>
  <!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "ab98733ee9a4402b9d5c901fd85cb67b"}}'></script><!-- End Cloudflare Web Analytics -->
</body>
</html>
"""


def cta(text="Catch the next break live on Whatnot"):
    return f"""        <div class="cta-box">
          <h2>{e(text)}</h2>
          <p>Follow <strong>outta_nowhere_cards</strong> and turn on alerts so you know the second we go live. Show announcements and hits land on Facebook first.</p>
          <div class="btn-row center">
            <a class="btn btn-whatnot btn-lg js-whatnot" href="{WHATNOT}" target="_blank" rel="noopener"><span class="live-dot"></span> Follow on Whatnot</a>
            <a class="btn btn-blue btn-lg js-facebook" href="{FACEBOOK}" target="_blank" rel="noopener"><span>Follow on Facebook</span></a>
            <a class="btn btn-tiktok btn-lg js-tiktok" href="{TIKTOK}" target="_blank" rel="noopener"><span>Follow on TikTok</span></a>
            <a class="btn btn-youtube btn-lg js-youtube" href="{YOUTUBE}" target="_blank" rel="noopener"><span>Watch on YouTube</span></a>
          </div>
        </div>"""


# ---------------- hits ----------------
def build_hit_images(hits):
    for wk in hits:
        for h in wk["hits"]:
            d = os.path.join(SITE, "images", "hits", wk["date"]); os.makedirs(d, exist_ok=True)
            base = os.path.join(d, h["slug"])
            # High-quality photos (Carl, Dec 2026). Images already on the site are kept as they are: never re-shrink them.
            # To rebuild one, delete its three files from onc-website/images/hits/<date>/ first.
            if not all(os.path.exists(base + x) for x in ("-card.webp", "-card.jpg", ".jpg")):
                im = Image.open(os.path.join(MEDIA, h["photo"])).convert("RGB")
                card = im.crop(tuple(h["card_rect"]))
                cw = min(960, card.width // 4 * 4)
                card = card.resize((cw, cw * 5 // 4), Image.LANCZOS)
                card.save(base + "-card.webp", "WEBP", quality=86, method=6)
                card.save(base + "-card.jpg", "JPEG", quality=88, optimize=True, progressive=True)
                fw = min(1600, im.width)
                im.resize((fw, round(im.height * fw / im.width)), Image.LANCZOS).save(base + ".jpg", "JPEG", quality=88, optimize=True, progressive=True)
            with Image.open(base + "-card.jpg") as done:
                h["_w"], h["_h"] = done.size
            h["_card"] = f'/images/hits/{wk["date"]}/{h["slug"]}-card'
            h["_full"] = f'/images/hits/{wk["date"]}/{h["slug"]}.jpg'


def nice_date(iso):
    d = datetime.date.fromisoformat(iso)
    return d.strftime("%A, %B ") + str(d.day) + d.strftime(", %Y")


def hit_card(h, wk, heading="h3", eager=0):
    alt = f'{wk["product"]} {h["player"]} {h["card"]} pulled live by Outta Nowhere Cards'
    return f"""          <figure class="hit-card">
            <a href="{h['_full']}" target="_blank" rel="noopener" aria-label="Full photo: {e(h['player'])}">
              <picture>
                <source srcset="{h['_card']}.webp?v=hq" type="image/webp">
                <img src="{h['_card']}.jpg?v=hq" width="{h['_w']}" height="{h['_h']}" {'loading="eager" fetchpriority="high"' if eager == 2 else ('loading="eager"' if eager else 'loading="lazy"')} decoding="async" alt="{e(alt)}">
              </picture>
            </a>
            <figcaption>
              <{heading}>{e(h['player'])}</{heading}>
              <p class="hit-card-desc">{e(h['card'])}</p>
              <p class="hit-card-meta">{e(h.get('meta') or (wk['product'] + ' · ' + h['team'] + ' spot'))}</p>
            </figcaption>
          </figure>"""


def hits_page(hits):
    weeks = sorted(hits, key=lambda w: w["date"], reverse=True)
    secs = []
    for wi, wk in enumerate(weeks):
        cards = "\n".join(hit_card(h, wk, eager=(0 if wi else (2 if i == 0 else (1 if i < 3 else 0)))) for i, h in enumerate(wk["hits"]))
        sid = f"hits-{wk['date']}" if not any(f'id="hits-{wk["date"]}"' in x for x in secs) else f"hits-{wk['date']}-{wk['product_url'].strip('/')}"
        secs.append(f"""        <section class="hit-week" id="{sid}">
          <h2>{e(nice_date(wk['date']))}</h2>
          <p class="hit-week-sub">{e(wk['break'])} · {e(wk['format'])} · <a href="{wk['product_url']}">{e(wk['product'])}</a></p>
          <div class="hits-grid">
{cards}
          </div>
        </section>""")
    names = ", ".join(list(dict.fromkeys(h["player"] for h in weeks[0]["hits"]))[:4])
    body = f"""        <h1 class="page-title"><span>Hits</span> pulled live</h1>
        <p class="page-lede">Every big pull from Outta Nowhere Cards breaks, ripped live on Whatnot. Autos, relics, numbered parallels and rookies. Tap a card for the full photo.</p>
      </div>
    </section>
    <section class="page-body">
      <div class="wrap">
{chr(10).join(secs)}
{cta("Want the next hit to be yours?")}
      </div>
    </section>"""
    return page("/hits/", "Card Break Hits | Outta Nowhere Cards",
                f"Hits pulled live in Outta Nowhere Cards breaks on Whatnot, newest first. Latest: {names}.",
                [("Home", "/"), ("Hits", "/hits/")], body,
                og_image=weeks[0]["hits"][0]["_full"])


def latest_hits_strip(hits, products=()):
    wk = sorted(hits, key=lambda w: w["date"], reverse=True)[0]
    same = [w for w in hits if w["date"] == wk["date"]]
    cards = "\n".join(hit_card(h, wk) for h in wk["hits"][:3])
    prods = " and ".join((f'<a href="{w["product_url"]}">{e(w["product"])}</a>' if w.get("product_url") else e(w["product"]))
                         + f" {e(w['format'].lower())}" for w in same)
    browse = " · ".join(f'<a href="/{p["slug"]}/">{e(p["name"])}</a>' for p in products)
    browse_html = f'\n        <p class="section-sub">Hits by product: {browse}</p>' if browse else ""
    return f"""    <!-- LATEST HITS (generated by onc-media/tools/site_pages.py) -->
    <section class="latest-hits" id="hits">
      <div class="wrap">
        <h2 class="section-title"><span>Latest</span> hits</h2>
        <p class="section-sub">Pulled live {e(nice_date(wk['date']))} in {prods}.</p>
        <div class="hits-grid">
{cards}
        </div>
        <div class="btn-row center"><a class="btn btn-blue btn-lg" href="/hits/"><span>See all hits</span></a></div>{browse_html}
      </div>
    </section>
    <!-- /LATEST HITS -->"""


# ---------------- guide pages ----------------
def faq(items):
    return "\n".join(f"""        <details>
          <summary>{e(q)}</summary>
          <p>{a}</p>
        </details>""" for q, a in items)


def card_breaks_page(products=()):
    prod_links = ", ".join(f'<a href="/{p["slug"]}/">{e(p["name"])}</a>' for p in products)
    body = f"""        <h1 class="page-title">What is a <span>card break?</span></h1>
        <p class="page-lede">A card break is when sealed boxes of trading cards are opened live on camera and the cards are split among the buyers. Here's how breaks work at Outta Nowhere Cards, and how to jump in on your first one.</p>
      </div>
    </section>
    <section class="page-body">
      <div class="wrap narrow prose">
        <h2>How do card breaks work?</h2>
        <p>Instead of buying a whole box yourself, you buy a <strong>spot</strong> in the break. When the spots are filled, the boxes get opened live, start to finish, and every card goes to the spot it belongs to. You see every pull the moment it happens. No edits.</p>
        <p>Breaks let you chase big cards from high-end product for a fraction of the cost of a full box, and they're a lot more fun with a live chat full of collectors pulling for the same hits.</p>

        <h2>Break formats on ONC shows</h2>
        <div class="break-grid two">
          <article class="break-card">
            <h3><a href="/team-breaks/">Team breaks</a></h3>
            <p>Buy a specific team and get every card for that team pulled from the box. ONC sells teams one at a time, so you get your team, not a pairing, unless you ask for a combo.</p>
          </article>
          <article class="break-card">
            <h3><a href="/random-breaks/">Random team breaks</a></h3>
            <p>Grab a spot at a lower price and get a team from Whatnot's random wheel, live on stream. Could be a sleeper, could be the hit of the morning.</p>
          </article>
          <article class="break-card">
            <h3>Treasure Box Pull</h3>
            <p>A tiered pull. You pull your card live, and if you land the right tier, you level up to the next box for a shot at something bigger.</p>
          </article>
          <article class="break-card">
            <h3>Singles &amp; sudden death auctions</h3>
            <p>Want one specific card? Bid on singles throughout the show. Sudden death auctions move fast: the last bid standing when the timer hits zero takes it.</p>
          </article>
        </div>

        <h2>Card break terms</h2>
        <dl class="terms">
          <dt>Hit</dt><dd>The big cards in a box: autographs, relics (cards with a piece of game-used jersey or bat) and low-numbered parallels.</dd>
          <dt>Numbered card (/50, /150)</dt><dd>A card stamped with a serial number, like 16/50, meaning only 50 exist.</dd>
          <dt>Parallel</dt><dd>A version of a base card with a different color or finish, often numbered.</dd>
          <dt>Rookie card (RC)</dt><dd>A player's first year of cards, usually the most collected.</dd>
          <dt>Hobby box</dt><dd>The version of a product sold through hobby shops, usually with guaranteed hits.</dd>
          <dt>Spot</dt><dd>Your place in a break: a team, a random team, or a pull.</dd>
        </dl>

        <h2>How to join your first break</h2>
        <ol class="plain-steps">
          <li>Download the free Whatnot app, or watch at whatnot.com.</li>
          <li>Search <strong>outta_nowhere_cards</strong>, follow, and turn on alerts.</li>
          <li>When a show is live, buy a spot in the break or bid on a single.</li>
          <li>Watch your cards get ripped live. Everything is checked out and paid for in Whatnot, and your cards are sent to the address on your Whatnot account.</li>
        </ol>
        <p>See the full <a href="/break-rules/">break rules &amp; FAQ</a>, what's on deck on the <a href="/#ondeck">homepage</a>, and recent pulls on the <a href="/hits/">Hits page</a>.</p>
{(chr(10) + '        <h2>See real breaks</h2>' + chr(10) + '        <p>Want to see what a break actually turns up? Every product we\'ve ripped live has its own page with the hits that came out of it: ' + prod_links + '.</p>' + chr(10)) if prod_links else ''}
        <h2>Card break questions</h2>
{faq(CARD_BREAK_FAQ)}
{cta()}
      </div>
    </section>"""
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": _re.sub(r"<[^>]+>", "", a)}}
        for q, a in CARD_BREAK_FAQ]}
    return page("/card-breaks/", "What Is a Card Break? How Live Breaks Work | Outta Nowhere Cards",
                "How live sports card breaks work: team breaks, random team breaks, Treasure Box Pulls and singles, plus card break terms and how to join your first break on Whatnot.",
                [("Home", "/"), ("What is a card break?", "/card-breaks/")], body,
                extra_head=f'\n  <script type="application/ld+json">{json.dumps(ld)}</script>')


CARD_BREAK_FAQ = [
    ("What is a card break?",
     "A card break is when sealed boxes or cases of trading cards are opened live on camera and the cards are split among the people who bought spots. Instead of buying the whole box yourself, you buy a piece of it."),
    ("How do card breaks work?",
     "You buy a spot during a live show, like a team or a random team. When every spot is filled, the product is opened live, start to finish, and each card goes to the spot it belongs to. You see every pull as it happens."),
    ("What are breaks in card collecting?",
     "Breaks are a way for collectors to share a box or case. Each buyer gets a slice of the product, usually by team, so you can chase cards from high-end products for less than the price of a full box."),
    ("What is a pick your team break?",
     'In a pick your team break (also called a team break) you choose the exact team you want and get every card for that team pulled from the product. ONC sells teams one at a time, solo, unless you ask for a combo. More on <a href="/team-breaks/">how our team breaks work</a>.'),
    ("What's the difference between a team break and a random break?",
     'In a team break you pick your team. In a <a href="/random-breaks/">random team break</a> you buy a spot at a lower price and get a team from Whatnot\'s random wheel, live on stream.'),
    ("Do I need to be watching to get my cards?", "To bid in an auction or grab a spot, you need to be in the live show. Once you own a spot, the cards are yours whether you stay to watch or not."),
    ("What sports do you break?", "Any card, any sport: baseball, football, basketball and more, plus non-sports and celebrity cards when a product has them. Product changes show to show."),
    ("How do I contact ONC?", 'Email <a href="mailto:info@on-cards.com">info@on-cards.com</a>, or message us on Facebook or Whatnot.'),
]


def team_breaks_page():
    body = f"""        <h1 class="page-title"><span>Team breaks</span> on Whatnot</h1>
        <p class="page-lede">Pick your team, watch the boxes get ripped live, and get every card for your team. Here's how team breaks work at Outta Nowhere Cards.</p>
      </div>
    </section>
    <section class="page-body">
      <div class="wrap narrow prose">
        <h2>How it works</h2>
        <ol class="plain-steps">
          <li><strong>Buy a team.</strong> Each team in the break is sold as its own spot during the live show on Whatnot.</li>
          <li><strong>We rip the product live.</strong> Every pack is opened on camera, start to finish.</li>
          <li><strong>You get every card for your team.</strong> Base, rookies, inserts, parallels and hits. All cards ship, base included.</li>
        </ol>

        <h2>One team per spot</h2>
        <p>ONC sells teams <strong>one at a time</strong>. You get your team, not a pairing with a weaker team, unless you specifically ask for a combo. It keeps it simple and fair: you know exactly what you're buying.</p>

        <h2>Why collectors like team breaks</h2>
        <ul class="checks">
          <li>Chase your favorite team or player collection (PC) in high-end product</li>
          <li>Pay for one team instead of a whole box</li>
          <li>Every card for your team, not just the hits</li>
          <li>Live on camera, so you see every pull</li>
        </ul>

        <h2>What we break</h2>
        <p>Any card, any sport, and the product changes show to show. See every product we've broken in <a href="/what-we-break/">What we break</a>, what's coming out in the <a href="/release-calendar/">release calendar</a>, and what's next on <a href="/#ondeck">On Deck</a>.</p>

        <h2>Questions</h2>
{faq([
    ("How much is a team?", "Team prices depend on the product and the team, and they're set during the show on Whatnot. Follow outta_nowhere_cards to see the lineup before it goes live."),
    ("When does my break run?", "During a scheduled show on Whatnot. Follow outta_nowhere_cards and turn on alerts to catch it. Full details in the <a href=\"/break-rules/\">break rules</a>."),
    ("What if my team doesn't hit?", "Every card for your team is yours, hit or not. That's part of breaking: some teams hit, some don't, and every pack is opened on camera so you see it all."),
    ("Can I buy two teams together?", "Yes, just ask in the chat. Teams are sold one at a time by default, and combos are available when you request one."),
])}
{cta("Grab your team at the next break")}
      </div>
    </section>"""
    return page("/team-breaks/", "Team Breaks: How Live Sports Card Team Breaks Work | Outta Nowhere Cards",
                "Buy a team, watch the boxes ripped live on Whatnot, and get every card for your team. How team breaks work at Outta Nowhere Cards, one team per spot.",
                [("Home", "/"), ("What is a card break?", "/card-breaks/"), ("Team breaks", "/team-breaks/")], body)


def random_breaks_page(hits):
    rnd = [w for w in hits if "andom" in w.get("format", "")] or hits   # only weeks that really were random breaks
    wk = sorted(rnd, key=lambda w: w["date"], reverse=True)[0]
    recent = ", ".join(f'{h["player"]} ({h["card"].lower()}, {h["team"]} spot)' for h in wk["hits"])
    body = f"""        <h1 class="page-title"><span>Random team</span> breaks</h1>
        <p class="page-lede">Lower-priced spots, teams assigned live on stream. Here's how random team breaks work at Outta Nowhere Cards.</p>
      </div>
    </section>
    <section class="page-body">
      <div class="wrap narrow prose">
        <h2>How it works</h2>
        <ol class="plain-steps">
          <li><strong>Grab a spot.</strong> Random spots cost less than picking a specific team.</li>
          <li><strong>Teams are assigned live.</strong> Once the spots are filled, each spot gets its team from Whatnot's random wheel, on stream for everyone to see.</li>
          <li><strong>We rip the product.</strong> Every card for your assigned team is yours: base, rookies, parallels and hits.</li>
        </ol>

        <h2>Why go random?</h2>
        <ul class="checks">
          <li>Cheaper way into high-end product</li>
          <li>Every spot has a shot at the hit of the break</li>
          <li>Sleepers happen: smaller teams can land the big card</li>
        </ul>

        <h2>Special spots</h2>
        <p>Some products include cards that don't belong to a team. When a product has celebrity or non-sports cards, like <a href="/2026-topps-allen-and-ginter/">2026 Topps Allen &amp; Ginter</a>, the break includes a <strong>Non-Sports / Celebs</strong> spot, and we sometimes save one spot for the end of the break to keep the energy up all the way through.</p>

        <h2>Recent random break hits</h2>
        <p>From our {e(wk['product'])} random team breaks on {e(nice_date(wk['date']))}: {e(recent)}. See them all on the <a href="/hits/">Hits page</a>.</p>

        <h2>Questions</h2>
{faq([
    ("How are teams assigned?", "With Whatnot's random wheel, live on stream after the spots are filled, so everyone sees the result at the same time. See the full <a href=\"/break-rules/\">break rules</a>."),
    ("Is a random spot cheaper than a team break?", "Usually, yes. Exact spot prices depend on the product and are set during the show on Whatnot."),
    ("What sports do you run random breaks for?", "Any sport, plus non-sports when a product has them. Follow outta_nowhere_cards on Whatnot to see the next lineup."),
])}
{cta("Grab a random spot at the next break")}
      </div>
    </section>"""
    return page("/random-breaks/", "Random Team Breaks: How They Work | Outta Nowhere Cards",
                "Grab a lower-priced spot and get a team assigned live on stream. How random team breaks work at Outta Nowhere Cards, with recent hits from our Whatnot breaks.",
                [("Home", "/"), ("What is a card break?", "/card-breaks/"), ("Random breaks", "/random-breaks/")], body)


def product_page(prod, hits):
    weeks = sorted([w for w in hits if w["product"] == prod["name"]], key=lambda w: w["date"], reverse=True)
    cards = "\n".join(hit_card(h, w) for w in weeks for h in w["hits"])
    dates = ", ".join(nice_date(w["date"]) for w in weeks)
    facts = "\n".join(f"          <li>{e(f)}</li>" for f in prod.get("facts", []))
    about = "\n".join(f"        <p>{a}</p>" for a in prod.get("about", []))
    src = prod.get("source")
    src_html = (f'        <p class="source-note">Product details from the published {e(prod["name"])} checklist (via <a href="{src["url"]}" target="_blank" rel="noopener">{e(src["name"])}</a>); the checklist is subject to change.</p>' if src else "")
    hits_html = (f"""        <h2>Hits we pulled live</h2>
        <p>{e(prod['name'])} breaks on {e(dates)}.</p>
      </div>
      <div class="wrap">
        <div class="hits-grid">
{cards}
        </div>
      </div>
      <div class="wrap narrow prose">""" if weeks else "")
    body = f"""        <h1 class="page-title">{e(prod['name'])} <span>breaks</span></h1>
        <p class="page-lede">{e(prod['lede'])}</p>
      </div>
    </section>
    <section class="page-body">
      <div class="wrap narrow prose">
{"        <h2>What's in a hobby box</h2>" + chr(10) + '        <ul class="checks">' + chr(10) + facts + chr(10) + "        </ul>" if facts else ""}
{"        <h2>About the product</h2>" + chr(10) + about if about else ""}
{src_html}
        <h2>How we broke it</h2>
        <p>{prod['how']}{(" Formats: " + ", ".join(f'<a href="/{"random-breaks" if "andom" in f else "team-breaks"}/">{e(f.lower())}</a>' for f in prod['formats']) + ".") if prod['formats'] else ""}</p>
{hits_html}
        <p>Product changes show to show. See <a href="/what-we-break/">everything we've broken</a> and <a href="/release-calendar/">what's coming out next</a>.</p>
{cta()}
      </div>
    </section>"""
    first = weeks[0]["hits"][0]["_full"] if weeks else "/images/og-image.jpg"
    return page(f"/{prod['slug']}/", f"{prod['name']} Breaks | Outta Nowhere Cards",
                f"{prod['name']}: what's in the box and the hits we pulled live in Outta Nowhere Cards breaks on Whatnot.",
                [("Home", "/"), ("What we break", "/what-we-break/"), (prod["name"], f"/{prod['slug']}/")], body, og_image=first)


def hub_page(products, hits):
    rows = []
    for prod in products:
        weeks = sorted([w for w in hits if w["product"] == prod["name"]], key=lambda w: w["date"], reverse=True)
        n = sum(len(w["hits"]) for w in weeks)
        thumb = weeks[0]["hits"][0]["_card"] if weeks else None
        img = (f'<picture><source srcset="{thumb}.webp?v=hq" type="image/webp"><img src="{thumb}.jpg?v=hq" width="{weeks[0]["hits"][0]["_w"]}" height="{weeks[0]["hits"][0]["_h"]}" loading="lazy" decoding="async" alt="{e(prod["name"])} hit"></picture>' if thumb else "")
        last = nice_date(weeks[0]["date"]) if weeks else ""
        rows.append(f"""          <a class="product-card" href="/{prod['slug']}/">
            {img}
            <div class="product-body">
              <h2>{e(prod['name'])}</h2>
              <p>{e(prod['sport'])}{(' · ' + e(", ".join(prod['formats']))) if prod['formats'] else ''}</p>
              <p class="muted">{('Last broken ' + e(last)) if last else ''}{(' · ' + str(n) + ' hits on the site') if n else ''}</p>
            </div>
          </a>""")
    body = f"""        <h1 class="page-title">What we <span>break</span></h1>
        <p class="page-lede">Any card. Any sport. Anytime. The product changes show to show, so here's everything we've ripped live on Whatnot, with the hits that came out of it.</p>
      </div>
    </section>
    <section class="page-body">
      <div class="wrap">
        <div class="product-grid">
{chr(10).join(rows)}
        </div>
      </div>
      <div class="wrap narrow prose">
        <h2>What's next?</h2>
        <p>Check <a href="/#ondeck">On Deck</a> for the next show, and the <a href="/release-calendar/">sports card release calendar</a> for what's coming out from Topps, Bowman and Panini. New to breaks? Start with <a href="/card-breaks/">what a card break is</a>.</p>
{cta()}
      </div>
    </section>"""
    return page("/what-we-break/", "What We Break: Products Ripped Live | Outta Nowhere Cards",
                "Every product Outta Nowhere Cards has broken live on Whatnot, with the hits pulled from each. Baseball, football, basketball and non-sports.",
                [("Home", "/"), ("What we break", "/what-we-break/")], body)


def week_monday(iso):
    d = datetime.date.fromisoformat(iso)
    return d - datetime.timedelta(days=d.weekday())


def short_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.strftime('%a %b ')}{d.day}"


def key_date(i):
    """Where an item sits on the calendar: its pre-order date while that's still ahead, else its release date
    (once pre-orders have opened, the item moves to its release week so past months don't linger on the page)."""
    pre = i.get("preorder")
    if pre and datetime.date.fromisoformat(pre) >= datetime.date.today():
        return pre
    return i["date"]


def release_li(i, indent, note=True):
    """One calendar row. Pre-order items show the pre-order date; on/after that date the release date appears too
    (assets/main.js reveals .rc-rel). Rows hide after the release date (data-release-date)."""
    pad = " " * indent
    pre = i.get("preorder")
    tag = '<span class="rc-tag pre">Pre-order</span>' if pre else ""
    rel = (f'<span class="rc-rel" data-show-from="{pre}" hidden>Pre-orders opened {short_date(pre)} &middot; '
           f'Releases <strong>{short_date(i["date"])}</strong></span>') if pre else ""
    nt = f'<span class="rc-note">{e(i["note"])}</span>' if note and i.get("note") else ""
    tp = i.get("topps") or []
    sold = [x["format"] for x in tp if x.get("soldout")]
    if tp and len(sold) == len(tp):
        so = '<span class="rc-sold">Pre-orders sold out on Topps.com</span>'
    elif sold:
        so = f'<span class="rc-sold">Sold out on Topps.com: {e(", ".join(sold))}</span>'
    else:
        so = ""
    return (f"""{pad}<li data-release-date="{i['date']}"><time datetime="{key_date(i)}">{short_date(key_date(i))}</time>
{pad}  <span class="rc-name">{(f'<a href="{PRODUCT_URLS[i["name"]]}">{e(i["name"])}</a>' if i['name'] in PRODUCT_URLS else e(i['name']))}</span>
{pad}  <span class="rc-tags">{tag}<span class="rc-tag">{e(i['sport'])}</span><span class="rc-tag brand">{e(i['brand'])}</span></span>{rel}{so}{nt}</li>""")


def release_page(rel):
    """Release calendar, built for the searches Google already shows it for (Nov 2026 Search Console):
    "sports card release calendar", "upcoming/new sports card releases", "sports card release dates", "topps release calendar"."""
    today = datetime.date.today()
    items = sorted([i for i in rel["items"] if datetime.date.fromisoformat(i["date"]) >= today - datetime.timedelta(days=1)],
                   key=lambda i: (key_date(i), i["name"]))
    years = sorted({datetime.date.fromisoformat(i["date"]).year for i in items} or {today.year})
    yr = str(years[0]) if len(years) == 1 else f"{years[0]}–{years[-1]}"
    checked = nice_date(rel["checked"])

    # "This week" box: everything dropping (or opening for pre-order) in the next 7 days
    soon = [i for i in items if today <= datetime.date.fromisoformat(key_date(i)) <= today + datetime.timedelta(days=7)]
    if soon:
        now_list = "\n".join(release_li(i, 12, note=False) for i in soon)
        now_html = f"""        <section class="rc-now" aria-labelledby="rc-now-h">
          <h2 id="rc-now-h">New sports card releases this week</h2>
          <ul class="rc-list">
{now_list}
          </ul>
        </section>"""
    else:
        nxt = items[:3]
        now_html = ("""        <section class="rc-now" aria-labelledby="rc-now-h">
          <h2 id="rc-now-h">Next sports card releases</h2>
          <ul class="rc-list">
""" + "\n".join(release_li(i, 12, note=False) for i in nxt) + """
          </ul>
        </section>""") if nxt else ""

    # month > week sections
    months = {}
    for i in items:
        d = datetime.date.fromisoformat(key_date(i))
        months.setdefault((d.year, d.month), {}).setdefault(week_monday(key_date(i)), []).append(i)
    secs, jump = [], []
    for (y, m), weeks in months.items():
        mid = f"m-{y}-{m:02d}"
        mname = datetime.date(y, m, 1).strftime("%B %Y")
        jump.append(f'<a href="#{mid}">{datetime.date(y, m, 1).strftime("%b %Y")}</a>')
        wk = []
        for mon, its in weeks.items():
            lis = "\n".join(release_li(i, 12) for i in its)
            wk.append(f"""          <h3 id="w-{mon.isoformat()}">Week of {mon.strftime('%B ')}{mon.day}</h3>
          <ul class="rc-list">
{lis}
          </ul>""")
        secs.append(f"""        <section class="rc-week" id="{mid}">
          <h2>{mname} sports card release dates</h2>
{chr(10).join(wk)}
        </section>""")
    jump_html = f'        <nav class="rc-jump" aria-label="Jump to month">Jump to: {" · ".join(jump)}</nav>' if len(jump) > 1 else ""

    # FAQ: general questions + one per flagged product
    def names(lst):
        return ", ".join(f"{i['name']} ({short_date(i['date'])})" for i in lst)
    gen = []
    if soon:
        gen.append(("What sports cards come out this week?",
                    f"Coming out this week: {names([i for i in soon if not i.get('preorder')] or soon)}. Dates can change, so check the manufacturer before you buy.", ""))
    topps = [i for i in items if i["brand"].lower() in ("topps", "bowman") and datetime.date.fromisoformat(i["date"]) >= today][:3]
    if topps:
        gen.append(("When is the next Topps release?",
                    f"The next Topps and Bowman releases on our calendar are {names(topps)}. Dates can change.", ""))
    panini = [i for i in items if i["brand"].lower() == "panini" and datetime.date.fromisoformat(i["date"]) >= today][:3]
    if panini:
        gen.append(("When is the next Panini release?",
                    f"The next Panini releases on our calendar are {names(panini)}. Dates can change.", ""))
    prod = [(f"When does {i['name']} come out?",
             f"{i['name']} is scheduled for {nice_date(i['date'])}, per the {i['source']}. Dates can change.", i["date"])
            for i in items if i.get("faq")]
    fixed = [
        ("Where do these release dates come from?",
         "From the Topps.com release calendar and the Cardsmiths Breaks release calendar, checked every week. Manufacturers move dates often, so a date here can change."),
        ("How often is the release calendar updated?", "Every week. Past releases drop off automatically."),
        ("Does Outta Nowhere Cards break every product on this calendar?",
         "No. This calendar covers what's coming out across the hobby. We pick products show to show; see <a href=\"/what-we-break/\">what we've broken</a> and <a href=\"/#ondeck\">what's on deck</a>."),
    ]
    dyn_html = "\n".join(f"""        <details{f' data-release-date="{d}"' if d else ''}>
          <summary>{e(q)}</summary>
          <p>{e(a)}</p>
        </details>""" for q, a, d in gen + prod)
    import re as _re
    ld_q = [(q, a) for q, a, _ in gen + prod] + [(q, _re.sub(r"<[^>]+>", "", a)) for q, a in fixed]
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in ld_q]}
    srcs = " and ".join(f'<a href="{x["url"]}" target="_blank" rel="noopener">{e(x["name"])}</a>' for x in rel["sources"])
    body = f"""        <h1 class="page-title">Sports card <span>release calendar</span> {yr}</h1>
        <p class="page-lede">Every upcoming sports card release from Topps, Bowman and Panini, week by week: baseball, football, basketball, soccer and non-sports. Updated every week. Last checked {e(checked)}.</p>
      </div>
    </section>
    <section class="page-body">
      <div class="wrap narrow prose">
{now_html}
{jump_html}
        <p class="rc-disclaimer">This is what's coming out in the hobby, not a list of what we're breaking. Product changes show to show, so <a href="/alerts/">get show alerts</a> or follow <strong>outta_nowhere_cards</strong> on Whatnot to see which releases we pick up.</p>
{chr(10).join(secs)}
        <p class="source-note">Release dates from the {srcs}. Dates often move; check the manufacturer before you buy.</p>

        <h2>Sports card release date questions</h2>
{dyn_html}
{faq(fixed)}
{cta("See which releases we rip live")}
      </div>
    </section>"""
    return page("/release-calendar/", "Sports Card Release Calendar: Upcoming Release Dates",
                f"Upcoming sports card release dates for Topps, Bowman and Panini: baseball, football, basketball and more. Updated weekly, last checked {short_nice(rel['checked'])}.",
                [("Home", "/"), ("Release calendar", "/release-calendar/")], body,
                extra_head=f'\n  <script type="application/ld+json">{json.dumps(faq_ld)}</script>')


def stats_badge(st):
    return f"""        <!-- WHATNOT STATS (generated) -->
        <a class="trust-badge" href="{st['url']}/reviews" target="_blank" rel="noopener">
          <span class="stars" aria-hidden="true">★★★★★</span>
          <span><strong>{e(st['rating'])}</strong> on Whatnot</span>
          <span class="dot">·</span><span>{st['reviews']} reviews</span>
          <span class="dot">·</span><span>{e(st['sold'])} sold</span>
          <span class="dot">·</span><span>{st['followers']} followers</span>
        </a>
        <!-- /WHATNOT STATS -->"""


def rules_page():
    body = f"""        <h1 class="page-title">Break <span>rules &amp; FAQ</span></h1>
        <p class="page-lede">How breaks work at Outta Nowhere Cards: how teams are assigned, which cards you get, and when your break runs.</p>
      </div>
    </section>
    <section class="page-body">
      <div class="wrap narrow prose">
        <h2>Quick answers</h2>
        <ul class="checks">
          <li>Random teams are assigned with Whatnot's random wheel, live on stream</li>
          <li>All cards ship, base cards included</li>
          <li>Non-team and non-sports card assignments are announced during the show</li>
          <li>Breaks run during scheduled shows on Whatnot</li>
        </ul>

        <h2>How do breaks work?</h2>
        <p>You buy a spot in a break during a live show on Whatnot. When the spots are filled, the product is opened on camera, start to finish, and each card goes to the spot it belongs to. New to breaks? Read <a href="/card-breaks/">what a card break is</a>.</p>

        <h3>Team breaks</h3>
        <p>Buy a specific team and you get every card for that team. Teams are sold one at a time, so you get your team, not a pairing, unless you ask for a combo. <a href="/team-breaks/">More on team breaks</a>.</p>

        <h3>Random team breaks</h3>
        <p>Buy a spot, and once the spots are filled, teams are assigned with <strong>Whatnot's random wheel</strong>, live on stream so everyone sees the result at the same time. <a href="/random-breaks/">More on random breaks</a>.</p>

        <h2>Which cards do I get?</h2>
        <p><strong>All cards ship</strong>, base cards included. Every card for your team or spot is yours: base, rookies, inserts, parallels and hits.</p>

        <h3>What about cards that don't belong to a team?</h3>
        <p>Some products include non-team cards (like checklists or multi-team cards) or non-sports and celebrity cards. How those are assigned is <strong>announced in the show</strong> before the break, so you know before you buy. Some products, like <a href="/2026-topps-allen-and-ginter/">2026 Topps Allen &amp; Ginter</a>, get their own <strong>Non-Sports / Celebs</strong> spot.</p>

        <h2>When is my break?</h2>
        <p>Breaks run during <strong>scheduled shows</strong> on Whatnot. Follow <strong>outta_nowhere_cards</strong> and turn on alerts so you know when the next show starts; upcoming lineups are posted on <a href="/#ondeck">On Deck</a> and the ONC Facebook page.</p>

        <h2>More questions</h2>
{faq([
    ("Do I need to be watching when my break runs?", "To buy a spot or bid, you need to be in the live show. Once you own a spot, the cards are yours whether you stay to watch or not."),
    ("How do I pay?", "Everything is checked out and paid for in the Whatnot app."),
    ("Where do my cards go?", "To the address on your Whatnot account."),
    ("How do I contact ONC?", 'Email <a href="mailto:info@on-cards.com">info@on-cards.com</a>, or message us on Facebook or Whatnot.'),
])}
{cta()}
      </div>
    </section>"""
    return page("/break-rules/", "Break Rules & FAQ: How ONC Card Breaks Work | Outta Nowhere Cards",
                "Outta Nowhere Cards break rules: random teams assigned with Whatnot's random wheel, all cards ship, non-team card assignments announced in the show, breaks run during scheduled shows.",
                [("Home", "/"), ("What is a card break?", "/card-breaks/"), ("Break rules & FAQ", "/break-rules/")], body)


def write(rel, text):
    p = os.path.join(SITE, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(text); print("wrote", rel)


def reviews_block(rv, st):
    def mask(h):
        return h[0] + "***" + h[-1] if len(h) > 2 else h[0] + "***"
    cards = []
    for r in rv["reviews"]:
        d = datetime.date.fromisoformat(r["date"])
        cards.append(f"""          <figure class="review-card">
            <div class="stars" aria-label="{r['rating']} out of 5 stars">{"★" * int(r['rating'])}</div>
            <blockquote>{e(r['text'])}</blockquote>
            <figcaption>{e(mask(r['handle']))} · Whatnot buyer · {d.strftime('%B %Y')}</figcaption>
          </figure>""")
    return f"""    <!-- REVIEWS (generated by onc-media/tools/site_pages.py from site/reviews.json) -->
    <section class="reviews" id="reviews">
      <div class="wrap">
        <h2 class="section-title"><span>What buyers</span> say</h2>
        <p class="section-sub">{e(st['rating'])} stars from {st['reviews']} reviews on Whatnot. A few of our favorites:</p>
        <div class="review-grid">
{chr(10).join(cards)}
        </div>
        <div class="btn-row center"><a class="btn btn-blue btn-lg" href="{rv['source']}" target="_blank" rel="noopener"><span>Read all {st['reviews']} reviews on Whatnot</span></a></div>
      </div>
    </section>
    <!-- /REVIEWS -->"""


def home_releases_block(rel):
    today = datetime.date.today()
    items = sorted([i for i in rel["items"] if datetime.date.fromisoformat(i["date"]) >= today],
                   key=lambda i: (key_date(i), i["name"]))[:14]
    lis = "\n".join(release_li(i, 10, note=False) for i in items)
    return f"""    <!-- RELEASES (generated by onc-media/tools/site_pages.py from site/releases.json) -->
    <section class="home-releases" id="releases">
      <div class="wrap narrow">
        <h2 class="section-title"><span>Coming out</span> next</h2>
        <p class="section-sub">New Topps, Bowman and Panini releases hitting the hobby. Updated weekly.</p>
        <ul class="rc-list" data-limit="7">
{lis}
        </ul>
        <div class="btn-row center"><a class="btn btn-blue btn-lg" href="/release-calendar/"><span>Full release calendar</span></a></div>
      </div>
    </section>
    <!-- /RELEASES -->"""



# ---------------- blog (short reads; posts in site/blog.json, only "published" ones go live) ----------------
import re as _re


def md_inline(t):
    t = e(t)
    t = _re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)

    def link(m):
        text, url = m.group(1), html.unescape(m.group(2))
        if not (url.startswith("https://") or url.startswith("/")):
            return text
        ext = ' target="_blank" rel="noopener"' if url.startswith("https://") and not url.startswith(BASE) else ""
        return f'<a href="{e(url)}"{ext}>{text}</a>'
    return _re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, t)


def md_render(text, pad=8):
    sp = " " * pad
    out = []
    for block in [b.strip() for b in text.replace("\r", "").split("\n\n") if b.strip()]:
        lines = block.split("\n")
        if block.startswith("### "):
            out.append(f"{sp}<h3>{md_inline(block[4:])}</h3>")
        elif block.startswith("## "):
            out.append(f"{sp}<h2>{md_inline(block[3:])}</h2>")
        elif all(l.startswith("- ") for l in lines):
            out.append(f"{sp}<ul>\n" + "\n".join(f"{sp}  <li>{md_inline(l[2:])}</li>" for l in lines) + f"\n{sp}</ul>")
        else:
            out.append(f"{sp}<p>{md_inline(' '.join(lines))}</p>")
    return "\n".join(out)


def read_minutes(p):
    words = len(_re.sub(r"[#*\-\[\]()]", " ", p["body"]).split())
    return max(1, round(words / 220))


def short_nice(iso):
    d = datetime.date.fromisoformat(iso)
    return d.strftime("%b ") + str(d.day) + d.strftime(", %Y")


def published_posts(blog):
    return sorted([p for p in blog.get("posts", []) if p.get("status") == "published"],
                  key=lambda p: (p["date"], p["slug"]), reverse=True)


def post_card(p, heading="h3"):
    return f"""          <article class="break-card post-card">
            <p class="post-meta">{short_nice(p['date'])} · {read_minutes(p)} min read</p>
            <{heading}><a href="/blog/{p['slug']}/">{e(p['title'])}</a></{heading}>
            <p>{e(p['description'])}</p>
            <a class="btn btn-blue btn-sm post-read" href="/blog/{p['slug']}/" aria-label="Read: {e(p['title'])}"><span>Read the post &rarr;</span></a>
          </article>"""


def blog_post_page(p, posts):
    url = f"/blog/{p['slug']}/"
    img = p.get("image") or "/images/og-image.jpg"
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "description": p["description"],
          "datePublished": p["date"], "dateModified": p.get("updated", p["date"]), "image": BASE + img,
          "mainEntityOfPage": BASE + url,
          "author": {"@type": "Organization", "name": "Outta Nowhere Cards", "url": BASE + "/"},
          "publisher": {"@type": "Organization", "name": "Outta Nowhere Cards", "logo": {"@type": "ImageObject", "url": BASE + "/images/logo.png"}}}
    more = [x for x in posts if x["slug"] != p["slug"]][:2]
    more_html = ("""
        <h2>More from the blog</h2>
        <div class="break-grid two">
""" + "\n".join(post_card(x) for x in more) + """
        </div>""") if more else ""
    body = f"""        <h1 class="page-title post-title">{e(p['title'])}</h1>
        <p class="post-meta">{short_nice(p['date'])} · {read_minutes(p)} min read · Outta Nowhere Cards</p>
        <p class="page-lede">{e(p['description'])}</p>
      </div>
    </section>
    <section class="page-body">
      <div class="wrap narrow prose post-body">
{md_render(p['body'])}
        <div class="post-next">
          <p><strong>Never miss a break:</strong> <a href="/alerts/">get an email</a> when we schedule a show and when we go live. Check what's dropping next on the <a href="/release-calendar/">release calendar</a>.</p>
        </div>
{more_html}
{cta()}
      </div>
    </section>"""
    return page(url, f"{p['title']} | Outta Nowhere Cards", p["description"],
                [("Home", "/"), ("Blog", "/blog/"), (p["title"], url)], body, og_image=img,
                extra_head=f'\n  <script type="application/ld+json">{json.dumps(ld)}</script>')


def blog_index_page(posts):
    cards = "\n".join(post_card(p, "h2") for p in posts) or '          <p>First post coming soon.</p>'
    body = f"""        <h1 class="page-title">The ONC <span>blog</span></h1>
        <p class="page-lede">Short reads for collectors: new releases, hot rookies, big pulls from our live breaks and what's moving in the hobby. Two to three minutes each.</p>
      </div>
    </section>
    <section class="page-body">
      <div class="wrap narrow">
        <div class="post-list">
{cards}
        </div>
{cta()}
      </div>
    </section>"""
    return page("/blog/", "Sports Card Blog: Releases, Rookies & Big Pulls | ONC",
                "Short sports card reads from Outta Nowhere Cards: new releases, hot rookies, big pulls from live breaks and what's moving in the hobby.",
                [("Home", "/"), ("Blog", "/blog/")], body)


def home_blog_block(posts):
    cards = "\n".join(post_card(p) for p in posts[:3])
    return f"""    <!-- BLOG (generated by onc-media/tools/site_pages.py from site/blog.json) -->
    <section class="home-blog" id="blog">
      <div class="wrap">
        <h2 class="section-title"><span>From the</span> blog</h2>
        <p class="section-sub">Quick reads on new releases, hot rookies and big pulls.</p>
        <div class="break-grid">
{cards}
        </div>
        <div class="btn-row center"><a class="btn btn-blue btn-lg" href="/blog/"><span>All posts</span></a></div>
      </div>
    </section>
    <!-- /BLOG -->"""

def replace_block(s, a, b, new, anchor_after=None, anchor_before=None):
    if a in s:
        return s[:s.index(a)] + new + s[s.index(b) + len(b):]
    if anchor_after:
        i = s.index(anchor_after) + len(anchor_after)
        return s[:i] + "\n" + new + s[i:]
    i = s.index(anchor_before)
    return s[:i] + new + "\n\n" + s[i:]


def main():
    hits = json.load(open(os.path.join(MEDIA, "site", "hits.json")))
    products = json.load(open(os.path.join(MEDIA, "site", "products.json")))
    rel = json.load(open(os.path.join(MEDIA, "site", "releases.json")))
    stats = json.load(open(os.path.join(MEDIA, "site", "stats.json")))
    PRODUCT_URLS.update({p["name"]: f"/{p['slug']}/" for p in products})
    build_hit_images(hits)
    write("hits/index.html", hits_page(hits))
    write("card-breaks/index.html", card_breaks_page(products))
    write("team-breaks/index.html", team_breaks_page())
    write("random-breaks/index.html", random_breaks_page(hits))
    write("break-rules/index.html", rules_page())
    write("what-we-break/index.html", hub_page(products, hits))
    for prod in products:
        write(f"{prod['slug']}/index.html", product_page(prod, hits))
    write("release-calendar/index.html", release_page(rel))
    bp = os.path.join(MEDIA, "site", "blog.json")
    blog = json.load(open(bp)) if os.path.exists(bp) else {"posts": []}
    posts = published_posts(blog)
    write("blog/index.html", blog_index_page(posts))
    for bpost in posts:
        write(f"blog/{bpost['slug']}/index.html", blog_post_page(bpost, posts))
    idx = os.path.join(SITE, "index.html"); s = open(idx).read()
    s = replace_block(s, "    <!-- LATEST HITS", "    <!-- /LATEST HITS -->", latest_hits_strip(hits, products),
                      anchor_before="    <!-- ===================== PILLARS ===================== -->")
    s = replace_block(s, "    <!-- RELEASES", "    <!-- /RELEASES -->", home_releases_block(rel),
                      anchor_before="    <!-- ===================== LIVE ON EBAY ===================== -->")
    rv = json.load(open(os.path.join(MEDIA, "site", "reviews.json")))
    s = replace_block(s, "    <!-- REVIEWS", "    <!-- /REVIEWS -->", reviews_block(rv, stats),
                      anchor_before="    <!-- ===================== PILLARS ===================== -->")
    s = replace_block(s, "        <!-- WHATNOT STATS", "        <!-- /WHATNOT STATS -->", stats_badge(stats),
                      anchor_after='        <p class="kicker">Live on Whatnot · <span>@outta_nowhere_cards</span></p>')
    if posts:
        s = replace_block(s, "    <!-- BLOG", "    <!-- /BLOG -->", home_blog_block(posts),
                          anchor_before="    <!-- ===================== PILLARS ===================== -->")
    open(idx, "w").write(s); print("updated index.html (latest hits, Whatnot stats, blog)")
    pages = ["/", "/hits/", "/what-we-break/", "/release-calendar/", "/card-breaks/", "/break-rules/", "/team-breaks/", "/random-breaks/"] + \
            [f"/{p['slug']}/" for p in products] + ["/alerts/", "/sell-your-cards/", "/privacy/", "/blog/"] + \
            [f"/blog/{p['slug']}/" for p in posts]
    prio = {"/": "1.0", "/release-calendar/": "0.9", "/alerts/": "0.7", "/privacy/": "0.3"}
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for p in pages:
        sm += f'  <url><loc>{BASE}{p}</loc><lastmod>{TODAY}</lastmod><priority>{prio.get(p, "0.8")}</priority></url>\n'
    sm += "</urlset>\n"
    write("sitemap.xml", sm)


if __name__ == "__main__":
    main()
