"""Builds the static GarrettNuddPhotography.com site into ./docs (served by GitHub Pages).

Edit the copy below and run:
    CONTACT_EMAIL="you@yourdomain.com" python3 build.py
Gallery contents come from the image folders, so adding/removing photos in
images/<gallery>/thumb + images/<gallery>/full and rebuilding updates the pages.
"""
import json, os, subprocess, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs")
DOMAIN = "https://www.garrettnuddphotography.com"
EMAIL = os.environ.get("CONTACT_EMAIL") or "email-not-set@example.com"
PHONE = "(407) 592-9332"
PHONE_TEL = "+14075929332"
INSTAGRAM = "https://instagram.com/garrettnudd"
FACEBOOK = "https://facebook.com/garrettnudd"


def dims(gallery):
    d = os.path.join(ROOT, "images", gallery, "thumb")
    out = []
    for f in sorted(os.listdir(d)):
        if not f.endswith(".webp"):
            continue
        r = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", os.path.join(d, f)],
                           capture_output=True, text=True).stdout
        w = int(re.search(r"pixelWidth: (\d+)", r).group(1))
        h = int(re.search(r"pixelHeight: (\d+)", r).group(1))
        out.append([f[:-5], w, h])
    return out


def full(name):
    return f"images/{name.rsplit('-', 1)[0]}/full/{name}.webp"


def thumb(name):
    return f"images/{name.rsplit('-', 1)[0]}/thumb/{name}.webp"


def big(name):
    """src + srcset for full-width images: phones get the 1000px file, large screens the full one."""
    return f'src="{full(name)}" srcset="{thumb(name)} 1000w, {full(name)} 2500w" sizes="100vw"'


NAV = [
    ("Weddings", "weddings.html"),
    ("Portraits", None),  # dropdown
    ("Editorial", "editorial.html"),
    ("About", "about.html"),
    ("Planners &amp; Venues", "planners.html"),
]


def header(active, over):
    items = []
    for label, href in NAV:
        if href is None:
            cls = ' class="active"' if active in ("families", "seniors") else ""
            items.append(
                f'<div class="dd"><a href="families.html"{cls}>Portraits</a><div class="dd-menu">'
                f'<a href="families.html">Families</a><a href="seniors.html">High School Seniors</a></div></div>')
        else:
            cls = ' class="active"' if href.startswith(active) and active else ""
            items.append(f'<a href="{href}"{cls}>{label}</a>')
    items.append('<a class="btn" href="contact.html">Inquire</a>')
    return f'''<header class="site-header{' over' if over else ''}">
  <a class="logo" href="index.html" aria-label="Garrett Nudd Photography home"><b>Garrett Nudd</b><small>Photography</small></a>
  <button class="burger" aria-label="Menu" aria-expanded="false"><span></span></button>
  <nav class="nav" aria-label="Main">{''.join(items)}</nav>
</header>'''


IG_STRIP = ["weddings-007", "families-016", "weddings-045", "seniors-002", "weddings-088",
            "editorial-018", "weddings-017", "families-021"]


def footer():
    ig = "".join(f'<a href="{INSTAGRAM}" target="_blank" rel="noopener" aria-label="Instagram"><img src="{thumb(n)}" alt="" loading="lazy"></a>' for n in IG_STRIP)
    return f'''<section class="bg-paper section tight center">
  <span class="eyebrow">Follow along</span>
  <h2><a href="{INSTAGRAM}" target="_blank" rel="noopener" style="text-decoration:none">@garrettnudd</a></h2>
</section>
<div class="ig">{ig}</div>
<footer class="site-footer">
  <div class="wrap">
    <div class="cols">
      <div>
        <a class="logo" href="index.html"><b>Garrett Nudd</b><small>Photography</small></a>
        <p>Wedding, family and portrait photography for real people and real moments. Based in Northwest Georgia, photographing celebrations around the world.</p>
      </div>
      <div><h4>Portfolio</h4><a href="weddings.html">Weddings</a><a href="families.html">Families</a><a href="seniors.html">High School Seniors</a><a href="editorial.html">Editorial</a></div>
      <div><h4>Studio</h4><a href="about.html">About Garrett</a><a href="planners.html">Planners &amp; Venues</a><a href="contact.html">Inquire</a></div>
      <div><h4>Contact</h4><a href="mailto:{EMAIL}">{EMAIL}</a><a href="tel:{PHONE_TEL}">{PHONE}</a><a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram</a><a href="{FACEBOOK}" target="_blank" rel="noopener">Facebook</a></div>
    </div>
    <div class="base"><span>&copy; <span id="yr">2026</span> Garrett Nudd Photography. All images &copy; Garrett Nudd.</span><span>Northwest Georgia &middot; Available worldwide</span></div>
  </div>
</footer>'''


def page(slug, title, desc, body, active="", over=True, og_image="weddings-003"):
    canonical = f"{DOMAIN}/" + ("" if slug == "index" else f"{slug}.html")
    schema = {
        "@context": "https://schema.org", "@type": "ProfessionalService",
        "name": "Garrett Nudd Photography", "url": DOMAIN, "email": EMAIL, "telephone": PHONE_TEL,
        "image": f"{DOMAIN}/{full(og_image)}",
        "address": {"@type": "PostalAddress", "addressRegion": "GA", "addressCountry": "US"},
        "areaServed": "Worldwide", "sameAs": [INSTAGRAM, FACEBOOK],
        "description": "Wedding, family, senior and editorial photographer based in Northwest Georgia, available worldwide.",
    }
    html_doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{DOMAIN}/{full(og_image)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Jost:wght@300;400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/site.css">
<script type="application/ld+json">{json.dumps(schema)}</script>
</head>
<body>
{header(active, over)}
<main>
{body}
</main>
{footer()}
<script src="js/site.js"></script>
</body>
</html>
'''
    with open(os.path.join(ROOT, f"{slug}.html"), "w") as f:
        f.write(html_doc)


def cta(img="weddings-104", eyebrow="Now booking", title="Let&rsquo;s tell your story",
        text="Dates fill quickly. Share a few details about your celebration and I&rsquo;ll be in touch personally.",
        button="Check My Availability"):
    return f'''<section class="cta">
  <img {big(img)} alt="" loading="lazy">
  <div class="narrow reveal"><span class="eyebrow">{eyebrow}</span><h2>{title}</h2>
  <p style="max-width:520px;margin:0 auto 2.2em">{text}</p>
  <a class="btn light" href="contact.html">{button}</a></div>
</section>'''


# ---------------------------------------------------------------- HOME
# (photo, focal point used when a portrait phone crops the landscape image)
HERO = [("weddings-003", "62% 50%"), ("weddings-023", "40% 50%"), ("weddings-047", "50% 50%"),
        ("weddings-016", "50% 50%"), ("weddings-090", "50% 50%")]


def build_home():
    slides = ""
    for n, (s, focus) in enumerate(HERO):
        attrs = big(s) + ' fetchpriority="high"'
        if n:  # later slides load just before they're shown
            attrs = big(s).replace('src="', 'data-src="').replace('srcset="', 'data-srcset="')
        slides += f'<div class="slide{" on first" if n == 0 else ""}"><img {attrs} style="object-position:{focus}" alt="Wedding photograph by Garrett Nudd"></div>'

    tiles = [("weddings", "weddings-038", "Weddings", "Love stories"),
             ("families", "families-008", "Families", "Portrait sessions"),
             ("seniors", "seniors-013", "Seniors", "Class portraits"),
             ("editorial", "editorial-007", "Editorial", "Published work")]
    tile_html = "".join(
        f'<a class="tile reveal" href="{g}.html"><img src="{thumb(i)}" alt="{t} photography" loading="lazy"><span class="t"><b>{t}</b><small>{s}</small></span></a>'
        for g, i, t, s in tiles)
    mosaic = [("weddings-062", "w2 h2"), ("weddings-002", "h2"), ("weddings-013", ""), ("weddings-008", "w2"),
              ("weddings-029", ""), ("weddings-019", "w2"), ("weddings-021", "w2"), ("weddings-081", "w2"), ("weddings-010", "w2")]
    mos = "".join(f'<a class="{c}" href="{full(n)}"><img src="{thumb(n)}" alt="Wedding photograph by Garrett Nudd" loading="lazy"></a>' for n, c in mosaic)
    body = f'''
<section class="hero" aria-label="Featured photographs">
  {slides}
  <div class="hero-copy">
    <span class="eyebrow">Wedding &amp; Portrait Photographer &middot; Georgia &amp; Worldwide</span>
    <h1>Real people. Real moments.</h1>
    <a class="btn light" href="contact.html">Check Your Date</a>
  </div>
  <div class="hero-dots"></div>
  <a class="scroll-cue" href="#intro">Scroll</a>
</section>

<section class="section" id="intro">
  <div class="wrap split">
    <div class="split-media reveal">
      <img src="{thumb('weddings-007')}" alt="Bride embracing her mother" loading="lazy" style="object-position:40% 50%">
      <img class="inset" src="{thumb('weddings-075')}" alt="" loading="lazy" style="object-fit:cover">
    </div>
    <div class="reveal">
      <span class="eyebrow">Hello, I&rsquo;m Garrett</span>
      <h2>I photograph the moments you&rsquo;ll want to feel again.</h2>
      <p class="lede">The tearful glance between a bride and her mother. The friends who can&rsquo;t stop laughing. The quiet minute you finally have to yourselves.</p>
      <p>I&rsquo;ve traveled the world chasing real weddings and real families with my camera. My approach is simple: be present, stay unobtrusive, and capture your day the way it actually felt &mdash; honest, beautiful and entirely yours.</p>
      <a class="link" href="about.html">More about me</a>
    </div>
  </div>
</section>

<section class="bg-paper">
  <div class="wrap creds">
    <div class="reveal"><strong>Top</strong><span>Destination Wedding Photographers in the World &mdash; <em class="script">Destination Weddings &amp; Honeymoons</em></span></div>
    <div class="reveal"><strong>50+</strong><span>Magazines, blogs &amp; books have published my work</span></div>
    <div class="reveal"><strong>Award</strong><span>Winner of multiple international wedding &amp; portrait awards</span></div>
    <div class="reveal"><strong>Teacher</strong><span>Instructor at national &amp; international workshops</span></div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="center reveal" style="margin-bottom:60px"><span class="eyebrow">The Portfolio</span><h2>Stories worth keeping</h2></div>
    <div class="tiles">{tile_html}</div>
  </div>
</section>

<section class="bleed">
  <img {big('weddings-025')} alt="" loading="lazy">
  <div class="narrow reveal">
    <blockquote>&ldquo;I love photographing real people, real weddings, real moments, and real families.&rdquo;</blockquote>
    <cite>Garrett Nudd</cite>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="center reveal" style="margin-bottom:60px"><span class="eyebrow">Recent Weddings</span><h2>From vows to the last dance</h2></div>
    <div class="mosaic reveal" data-lightbox>{mos}</div>
    <p class="center" style="margin-top:50px"><a class="btn" href="weddings.html">View the Wedding Gallery</a></p>
  </div>
</section>

<section class="section bg-sand">
  <div class="wrap">
    <div class="center reveal" style="margin-bottom:70px"><span class="eyebrow">The Experience</span><h2>Simple, personal, unforgettable</h2></div>
    <div class="steps">
      <div class="step reveal"><h3>Say hello</h3><p>Tell me about your plans through the inquiry form. I reply personally to every message &mdash; no automated replies.</p></div>
      <div class="step reveal"><h3>Let&rsquo;s talk</h3><p>We&rsquo;ll connect by phone or video to hear your story, what matters most to you, and how you picture the day.</p></div>
      <div class="step reveal"><h3>Plan together</h3><p>I&rsquo;ll help shape a timeline around the best light, coordinate with your planner, and handle the details so you don&rsquo;t have to.</p></div>
      <div class="step reveal"><h3>Relive it</h3><p>Your images arrive in a beautiful online gallery to share with family and friends, ready to become heirloom prints and albums.</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap split rev">
    <div class="split-media reveal"><img src="{thumb('weddings-073')}" alt="Couple portrait at a wedding" loading="lazy"></div>
    <div class="reveal">
      <span class="eyebrow">For Planners &amp; Venues</span>
      <h2>A calm, trusted partner on the day</h2>
      <p>I know how hard you work to make each celebration seamless. I arrive prepared, respect your timeline, work quietly alongside your team, and make sure your beautiful design is captured &mdash; and shared with you.</p>
      <a class="link" href="planners.html">Working together</a>
    </div>
  </div>
</section>

{cta()}
'''
    page("index", "Garrett Nudd Photography | Wedding &amp; Portrait Photographer, Georgia &amp; Worldwide",
         "Award-winning wedding, family and senior photographer Garrett Nudd captures real people and real moments in Georgia and around the world. Check your date today.",
         body, active="index")


# ---------------------------------------------------------------- GALLERIES
GALLERIES = {
    "weddings": dict(
        title="Weddings", banner="weddings-014", eyebrow="The Portfolio", h="Weddings", nav="Weddings",
        intro="Every wedding has its own rhythm &mdash; the nerves and the giggles, the hush before the vows, the joy that spills onto the dance floor. I&rsquo;m there for all of it, documenting your day honestly and beautifully, from intimate backyard ceremonies to destination celebrations around the world.",
        meta="Wedding photography by Garrett Nudd, named one of the top destination wedding photographers in the world. Real, emotional, timeless wedding photos in Georgia and worldwide.",
        cta=dict(), alt="Wedding photograph by Garrett Nudd"),
    "families": dict(
        title="Families", banner="families-013", eyebrow="Portraits", h="Families", nav="Families",
        intro="Kids grow up in the blink of an eye. Family sessions are relaxed and unhurried &mdash; time outdoors, real interaction and plenty of laughter &mdash; so the portraits you hang on your walls look and feel like your family.",
        meta="Natural, joyful family portrait photography by Garrett Nudd in Northwest Georgia and beyond.",
        cta=dict(img="families-014", eyebrow="Family sessions", title="Let&rsquo;s capture this season",
                 text="Tell me a little about your family and where you&rsquo;d love to be photographed.",
                 button="Plan a Family Session"), alt="Family portrait by Garrett Nudd"),
    "seniors": dict(
        title="High School Seniors", banner="seniors-013", eyebrow="Portraits", h="Seniors", nav="Seniors",
        intro="Senior portraits should look like you &mdash; your style, your interests, your personality. Whether it&rsquo;s the court, the field, downtown streets or a quiet meadow, we&rsquo;ll create images you&rsquo;re genuinely proud to share.",
        meta="Creative high school senior portraits by Garrett Nudd that capture personality, style and passion.",
        cta=dict(img="seniors-006", eyebrow="Class portraits", title="Your senior year, your way",
                 text="Book your senior session and let&rsquo;s plan something that&rsquo;s uniquely you.",
                 button="Book a Senior Session"), alt="High school senior portrait by Garrett Nudd"),
    "editorial": dict(
        title="Editorial", banner="editorial-013", eyebrow="Published Work", h="Editorial", nav="Editorial",
        intro="My work has appeared in more than 50 wedding and photography magazines, blogs and books. Here is a collection of editorial, styled and published work &mdash; from design-forward shoots to stories in print.",
        meta="Editorial and published photography by Garrett Nudd, featured in more than 50 wedding and photography magazines, blogs and books.",
        cta=dict(img="editorial-009", eyebrow="Collaborate", title="Have a project in mind?",
                 text="I love collaborating with designers, publications and brands. Let&rsquo;s create something beautiful.",
                 button="Start a Conversation"), alt="Editorial photograph by Garrett Nudd"),
}


def gnav(active):
    links = []
    for g, v in GALLERIES.items():
        cls = ' class="active"' if g == active else ""
        links.append(f'<a href="{g}.html"{cls}>{v["nav"]}</a>')
    return '<nav class="gnav" aria-label="Galleries">' + "".join(links) + "</nav>"


def build_gallery(g):
    v = GALLERIES[g]
    items = dims(g)
    body = f'''
<section class="banner">
  <img {big(v['banner'])} alt="{v['alt']}">
  <div class="copy"><span class="eyebrow">{v['eyebrow']}</span><h1>{v['h']}</h1></div>
</section>
<section class="section tight">
  <div class="narrow center reveal"><p class="lede">{v['intro']}</p></div>
</section>
{gnav(g)}
<div class="gallery" data-set="{g}" data-alt="{v['alt']}" data-items='{json.dumps(items, separators=(",", ":"))}'></div>
<section class="section tight center"><a class="btn" href="contact.html">Inquire About Your Date</a></section>
{cta(**v['cta'])}
'''
    page(g, f"{v['title']} | Garrett Nudd Photography", v["meta"], body, active=g, og_image=v["banner"])


# ---------------------------------------------------------------- ABOUT
def build_about():
    press = ["editorial-005", "editorial-030", "editorial-024"]
    press_html = "".join(f'<figure class="reveal"><a href="{full(p)}"><img src="{thumb(p)}" alt="Published feature of Garrett Nudd&rsquo;s photography" loading="lazy"></a></figure>' for p in press)
    body = f'''
<section class="banner" style="height:70vh">
  <img {big('weddings-088')} alt="Couple dancing on a checkered floor">
  <div class="copy"><span class="eyebrow">About</span><h1>Hi, I&rsquo;m Garrett</h1></div>
</section>

<section class="section">
  <div class="wrap split">
    <div class="split-media reveal"><img {big('about-001')} alt="Garrett Nudd with his family" style="aspect-ratio:4/3.4"></div>
    <div class="reveal">
      <span class="eyebrow">Photographer &middot; Storyteller</span>
      <h2>Real people, real weddings, real moments.</h2>
      <p class="lede">I love photographing real people, real weddings, real moments, and real families.</p>
      <p>I am eternally grateful to the thousands of people who have opened their hearts and lives as I&rsquo;ve traveled the world chasing them with my camera. They&rsquo;ve been authentic, trusting and vulnerable &mdash; and that&rsquo;s something I treasure.</p>
      <p>My wife, Joy, and I live with our three spirited daughters in rural Northwest Georgia, in the foothills of the Appalachian Mountains. Our girls are our best friends and represent the best of both of us.</p>
      <p class="signature">Garrett</p>
    </div>
  </div>
</section>

<section class="section bg-paper">
  <div class="narrow center reveal">
    <span class="eyebrow">Professional Accolades</span>
    <h2>Recognized around the world</h2>
  </div>
  <div class="wrap" style="margin-top:50px">
    <div class="creds">
      <div class="reveal"><strong>Top</strong><span>Named one of the Top Destination Wedding Photographers in the World by <em class="script">Destination Weddings &amp; Honeymoons</em></span></div>
      <div class="reveal"><strong>50+</strong><span>Published in wedding &amp; photography magazines, blogs &amp; books</span></div>
      <div class="reveal"><strong>Award</strong><span>Winner of multiple international wedding &amp; portrait awards</span></div>
      <div class="reveal"><strong>Teacher</strong><span>Instructor at national &amp; international photography workshops</span></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="center reveal" style="margin-bottom:60px"><span class="eyebrow">As Featured In</span><h2>In print</h2></div>
    <div class="press" data-lightbox>{press_html}</div>
  </div>
</section>

<section class="section bg-sand">
  <div class="wrap">
    <div class="center reveal" style="margin-bottom:60px"><span class="eyebrow">What to expect</span><h2>How I work</h2></div>
    <div class="features">
      <div class="reveal"><h3>Present, not posed</h3><p>Most of your day unfolds naturally in front of my camera. When I do direct, it&rsquo;s gentle and quick &mdash; so you can get back to your guests.</p></div>
      <div class="reveal"><h3>Experienced everywhere</h3><p>From mountain chapels to ballrooms to beaches abroad, years of destination work mean I&rsquo;m calm and ready in any setting and any light.</p></div>
      <div class="reveal"><h3>Made to last</h3><p>Timeless color and black-and-white images designed to feel as meaningful in fifty years as they do today.</p></div>
    </div>
  </div>
</section>
{cta()}
'''
    page("about", "About Garrett Nudd | Wedding &amp; Portrait Photographer",
         "Meet Garrett Nudd, an award-winning wedding and portrait photographer based in Northwest Georgia, named one of the top destination wedding photographers in the world.",
         body, active="about", og_image="about-001")


# ---------------------------------------------------------------- PLANNERS
def build_planners():
    body = f'''
<section class="banner">
  <img {big('weddings-110')} alt="Wedding ceremony aisle with dramatic lighting">
  <div class="copy"><span class="eyebrow">For Planners, Designers &amp; Venues</span><h1>Let&rsquo;s make beautiful work together</h1></div>
</section>

<section class="section">
  <div class="narrow center reveal">
    <p class="lede">You pour months into every detail. My job is to honor that work &mdash; to show up prepared, protect your timeline, care for your clients, and capture the experience you designed so it lives on long after the last guest leaves.</p>
  </div>
</section>

<section class="section bg-paper">
  <div class="wrap">
    <div class="center reveal" style="margin-bottom:70px"><span class="eyebrow">Working with Garrett</span><h2>A partner you can count on</h2></div>
    <div class="features">
      <div class="reveal"><h3>Timeline-friendly</h3><p>I review your run-of-show in advance and build photography around it &mdash; never the other way around.</p></div>
      <div class="reveal"><h3>Quiet on the floor</h3><p>Unobtrusive, professional and easy to work with, so your team can do its job and your clients stay relaxed.</p></div>
      <div class="reveal"><h3>Your design, documented</h3><p>Tablescapes, florals, lighting, the room before guests arrive &mdash; the details you created are photographed with care.</p></div>
      <div class="reveal"><h3>Images to share</h3><p>Planners and venues receive a selection of images for their own portfolios and social media, with credits provided.</p></div>
      <div class="reveal"><h3>Destination-ready</h3><p>Named one of the top destination wedding photographers in the world and comfortable traveling wherever your clients celebrate.</p></div>
      <div class="reveal"><h3>Published experience</h3><p>Work featured in 50+ magazines, blogs and books &mdash; and happy to collaborate on submissions that showcase your team.</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="mosaic reveal" data-lightbox>
      <a class="w2 h2" href="{full('weddings-020')}"><img src="{thumb('weddings-020')}" alt="Reception table design" loading="lazy"></a>
      <a class="w2" href="{full('weddings-081')}"><img src="{thumb('weddings-081')}" alt="Reception venue" loading="lazy"></a>
      <a class="w2" href="{full('weddings-001')}"><img src="{thumb('weddings-001')}" alt="Garden gazebo ceremony site" loading="lazy"></a>
      <a class="w2" href="{full('weddings-006')}"><img src="{thumb('weddings-006')}" alt="String lights and vintage car" loading="lazy"></a>
      <a class="w2" href="{full('weddings-062')}"><img src="{thumb('weddings-062')}" alt="Ballroom reception" loading="lazy"></a>
    </div>
  </div>
</section>
{cta(img="weddings-081", eyebrow="Referrals &amp; collaborations", title="Have a couple in mind?",
     text="Whether you&rsquo;re checking a date for a client or planning a styled collaboration, I&rsquo;d love to hear from you.",
     button="Contact Garrett")}
'''
    page("planners", "For Wedding Planners &amp; Venues | Garrett Nudd Photography",
         "Wedding planners, designers and venues: partner with Garrett Nudd, an award-winning destination wedding photographer who respects your timeline and showcases your work.",
         body, active="planners", og_image="weddings-110")


# ---------------------------------------------------------------- CONTACT
def build_contact():
    body = f'''
<section class="banner" style="height:62vh">
  <img {big('weddings-045')} alt="Couple among flowers">
  <div class="copy"><span class="eyebrow">Inquire</span><h1>Let&rsquo;s connect</h1></div>
</section>

<section class="section">
  <div class="wrap split" style="align-items:start">
    <div class="contact-side reveal">
      <span class="eyebrow">Say hello</span>
      <h2>I&rsquo;d love to hear your story.</h2>
      <p class="lede" style="margin-bottom:1.4em">Tell me about your wedding, family portraits or senior session &mdash; or, if you&rsquo;re a planner or venue, the couple you&rsquo;re working with.</p>
      <p><a href="mailto:{EMAIL}">{EMAIL}</a></p>
      <p><a href="tel:{PHONE_TEL}">{PHONE}</a> &nbsp;&middot;&nbsp; <a href="sms:{PHONE_TEL}">Text me</a></p>
      <p><a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram</a> &nbsp;&middot;&nbsp; <a href="{FACEBOOK}" target="_blank" rel="noopener">Facebook</a></p>
      <p style="margin-top:2em;color:var(--muted)">Based in Northwest Georgia &middot; Available worldwide</p>
      <img src="{thumb('weddings-011')}" alt="" loading="lazy" style="margin-top:40px;aspect-ratio:4/3;object-fit:cover;width:100%">
    </div>
    <form class="form inquiry reveal" name="inquiry" method="POST" action="thank-you.html" data-netlify="true" netlify-honeypot="bot-field" data-email="{EMAIL}">
      <input type="hidden" name="form-name" value="inquiry">
      <p class="hp"><label>Leave this empty <input name="bot-field"></label></p>
      <div><label for="f-name">Your name *</label><input id="f-name" name="name" required autocomplete="name"></div>
      <div><label for="f-partner">Partner&rsquo;s name</label><input id="f-partner" name="partner_name"></div>
      <div><label for="f-email">Email *</label><input id="f-email" type="email" name="email" required autocomplete="email"></div>
      <div><label for="f-phone">Phone</label><input id="f-phone" type="tel" name="phone" autocomplete="tel"></div>
      <div><label for="f-who">I am a&hellip; *</label>
        <select id="f-who" name="i_am_a" required>
          <option value="">Select one</option><option>Couple getting married</option><option>Wedding planner / designer</option>
          <option>Venue</option><option>Family</option><option>High school senior / parent</option><option>Publication / brand</option><option>Other</option>
        </select></div>
      <div><label for="f-type">Session type *</label>
        <select id="f-type" name="session_type" required>
          <option value="">Select one</option><option>Wedding</option><option>Destination wedding</option><option>Elopement</option>
          <option>Engagement</option><option>Family portraits</option><option>Senior portraits</option><option>Editorial / commercial</option>
        </select></div>
      <div><label for="f-date">Event date</label><input id="f-date" type="date" name="event_date"></div>
      <div><label for="f-guests">Estimated guest count</label><input id="f-guests" name="guest_count" inputmode="numeric"></div>
      <div class="full"><label for="f-venue">Venue &amp; location</label><input id="f-venue" name="venue_and_location"></div>
      <div class="full"><label for="f-planner">Planner (if any)</label><input id="f-planner" name="planner"></div>
      <div class="full"><label for="f-msg">Tell me about your day &mdash; what matters most to you? *</label><textarea id="f-msg" name="message" required></textarea></div>
      <div class="full"><label for="f-heard">How did you hear about me?</label><input id="f-heard" name="how_did_you_hear"></div>
      <div class="full"><button class="btn solid" type="submit">Send Inquiry</button>
        <p class="form-note" style="margin-top:16px">I personally reply to every inquiry. If you don&rsquo;t hear back within two business days, please email or text me directly.</p></div>
    </form>
  </div>
</section>
'''
    page("contact", "Inquire | Garrett Nudd Photography",
         "Check availability for your wedding, family or senior session with award-winning photographer Garrett Nudd.",
         body, active="contact", og_image="weddings-045")


def build_thanks():
    body = f'''
<section class="cta" style="min-height:100vh;display:flex;align-items:center;justify-content:center">
  <img {big('weddings-047')} alt="">
  <div class="narrow"><span class="eyebrow">Thank you</span><h1>Your note is on its way</h1>
  <p style="max-width:520px;margin:0 auto 2.2em">Thank you for reaching out. I read every inquiry personally and will be in touch soon. In the meantime, take a look around the galleries.</p>
  <a class="btn light" href="weddings.html">View Weddings</a></div>
</section>'''
    page("thank-you", "Thank You | Garrett Nudd Photography", "Thank you for your inquiry.", body)


def build_extras():
    pages = ["", "weddings.html", "families.html", "seniors.html", "editorial.html", "about.html", "planners.html", "contact.html"]
    with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for p in pages:
            f.write(f"  <url><loc>{DOMAIN}/{p}</loc></url>\n")
        f.write("</urlset>\n")
    with open(os.path.join(ROOT, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\nDisallow: /thank-you.html\nSitemap: {DOMAIN}/sitemap.xml\n")
    with open(os.path.join(ROOT, "favicon.svg"), "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#1f1c19"/>'
                '<text x="32" y="43" font-family="Georgia,serif" font-size="30" fill="#f7f3ee" text-anchor="middle" letter-spacing="1">GN</text></svg>')
    with open(os.path.join(ROOT, "CNAME"), "w") as f:  # GitHub Pages custom domain
        f.write(DOMAIN.split("://", 1)[1] + "\n")
    open(os.path.join(ROOT, ".nojekyll"), "w").close()  # serve files as-is
    with open(os.path.join(ROOT, "404.html"), "w") as f:
        f.write('<!DOCTYPE html><meta http-equiv="refresh" content="0;url=/"><title>Garrett Nudd Photography</title>')


if __name__ == "__main__":
    if EMAIL.endswith("example.com"):
        print("NOTE: CONTACT_EMAIL not set; pages use a placeholder address.")
    build_home()
    for g in GALLERIES:
        build_gallery(g)
    build_about()
    build_planners()
    build_contact()
    build_thanks()
    build_extras()
    print("Built:", sorted(f for f in os.listdir(ROOT) if f.endswith(".html")))
