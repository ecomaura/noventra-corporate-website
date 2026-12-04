#!/usr/bin/env python3
"""Generates the static pages. Run: python3 build.py  (bump VERSION to bust caches)."""
VERSION = "1.1.0"
V = f"?v={VERSION}"
EMAIL = "info@noventracorporate.co.in"

P = {  # svg icon paths (24x24 stroke icons)
"users": '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17" cy="9" r="2.5"/><path d="M17 14c2.6 0 4.5 2 4.5 4.5"/>',
"search": '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>',
"calendar": '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/>',
"shield": '<path d="M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
"chart": '<rect x="4" y="12" width="4" height="8"/><rect x="10" y="4" width="4" height="16"/><rect x="16" y="9" width="4" height="11"/>',
"cap": '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2.5 9 2.5 12 0v-5"/>',
"layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
"cart": '<path d="M3 4h3l2 11h10l2-8H7"/><circle cx="9" cy="20" r="1.4"/><circle cx="17" cy="20" r="1.4"/>',
"building": '<rect x="5" y="3" width="14" height="18"/><path d="M9 7h2M13 7h2M9 11h2M13 11h2M10 21v-4h4v4"/>',
"arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
"check": '<path d="M5 12l5 5 9-10"/>',
"mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
"phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 005 5L15 13l5 2v4a2 2 0 01-2 2A16 16 0 013 6a2 2 0 012-2z"/>',
"whatsapp": '<path d="M12 3a9 9 0 00-7.8 13.5L3 21l4.6-1.2A9 9 0 1012 3z"/><path d="M9 8.5c0 3.5 3 6.5 6.5 6.5l1-1.5-2-1-1 .8a4 4 0 01-2-2l.8-1-1-2z"/>',
"menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
"close": '<path d="M6 6l12 12M18 6L6 18"/>',
"chev": '<path d="M6 9l6 6 6-6"/>',
"factory": '<path d="M3 21V10l6 3v-3l6 3V6h4v15z"/>',
"truck": '<rect x="2" y="7" width="11" height="9"/><path d="M13 10h4l3 3v3h-7"/><circle cx="7" cy="18" r="1.8"/><circle cx="17" cy="18" r="1.8"/>',
"store": '<path d="M4 9l1-5h14l1 5"/><path d="M4 9a2.5 2.5 0 005 0 2.5 2.5 0 006 0 2.5 2.5 0 005 0M5 11v9h14v-9"/>',
"laptop": '<rect x="5" y="5" width="14" height="10" rx="1"/><path d="M2 19h20"/>',
"box": '<path d="M12 3l8 4v10l-8 4-8-4V7z"/><path d="M4 7l8 4 8-4M12 11v10"/>',
"briefcase": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5h6v2M3 13h18"/>',
"rocket": '<path d="M12 3c4 2 6 6 5 11l-3 3h-4l-3-3C6 9 8 5 12 3z"/><circle cx="12" cy="10" r="1.5"/><path d="M8 17l-3 4M16 17l3 4"/>',
"trending": '<path d="M3 17l6-6 4 4 8-8M15 7h6v6"/>',
"file": '<path d="M7 3h8l4 4v14H7z"/><path d="M15 3v4h4M10 12h6M10 16h6"/>',
"book": '<path d="M4 5a2 2 0 012-2h13v15H6a2 2 0 00-2 2z"/><path d="M4 20a2 2 0 002 2h13v-4"/>',
"download": '<path d="M12 4v11M7 11l5 5 5-5M5 20h14"/>',
"clipboard": '<rect x="6" y="4" width="12" height="17" rx="2"/><path d="M9 4h6v3H9zM9 12h6M9 16h4"/>',
"target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
"cycle": '<path d="M20 11a8 8 0 00-14-4M4 4v4h4M4 13a8 8 0 0014 4M20 20v-4h-4"/>',
"image": '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="M3 17l5-5 4 4 3-3 6 5"/>',
"pin": '<path d="M12 21s7-6 7-11a7 7 0 10-14 0c0 5 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>',
"heart": '<path d="M12 20s-8-5-8-11a4.5 4.5 0 018-2.5A4.5 4.5 0 0120 9c0 6-8 11-8 11z"/>',
"cog": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2"/>',
"gift": '<rect x="3" y="8" width="18" height="4"/><path d="M5 12v9h14v-9M12 8v13M12 8c-3 0-4-4-1.5-4S12 8 12 8zm0 0c3 0 4-4 1.5-4S12 8 12 8z"/>',
}
SPRITE = "<svg width='0' height='0' style='position:absolute' aria-hidden='true'>" + "".join(
    f"<symbol id='i-{k}' viewBox='0 0 24 24'>{v}</symbol>" for k, v in P.items()) + "</svg>"

import re
def slug(t): return re.sub(r"[^a-z0-9]+","-",t.lower()).strip("-")

def ic(n, cls=""):
    return f'<svg class="ic {cls}" aria-hidden="true"><use href="#i-{n}"/></svg>'

NAV = [("index.html", "Home"), ("about.html", "About"), ("services.html", "Services"), ("hr-store.html", "HR Store"),
       ("knowledge-centre.html", "Knowledge Centre"), ("industries.html", "Industries"), ("contact.html", "Contact")]
SERVICES = [
 ("users", "HR Consulting", "Set up and improve HR processes, policies, SOPs and employee management systems."),
 ("search", "Recruitment & Staffing", "Support with talent acquisition, hiring workflows and recruitment tracking."),
 ("calendar", "Payroll Support", "Payroll verification, attendance tracking, leave management and related controls."),
 ("file", "HR Documentation & SOPs", "Offer letters, policies, handbooks and SOPs written for how your business actually runs."),
 ("shield", "HR Audit & Compliance", "Statutory compliance reviews, documentation checks and audit readiness."),
 ("chart", "HR Analytics & MIS", "Reports, dashboards and Excel-based tools for better workforce visibility and decisions."),
 ("cap", "Corporate Training", "Improve employee capabilities, leadership and workplace effectiveness."),
 ("layers", "Business Process Consulting", "Streamline operational workflows and internal management processes."),
 ("cycle", "Employee Lifecycle Management", "From onboarding to exit: consistent, documented steps at every stage."),
]
INDUSTRIES = [
 ("truck", "Logistics & Supply Chain", "Workforce planning, driver and warehouse HR, attendance and shift-linked payroll."),
 ("factory", "Manufacturing", "Contract labour compliance, shop-floor attendance, wage structures and statutory records."),
 ("store", "Retail", "Multi-outlet hiring, roster and attendance control, incentive and payroll support."),
 ("laptop", "IT & Technology", "Talent pipelines, onboarding, policy frameworks and performance cycles."),
 ("box", "Export & Trading", "Lean HR operations, documentation and compliance for fast-moving teams."),
 ("briefcase", "Professional Services", "Engagement-linked HR processes, role clarity and people analytics."),
 ("rocket", "Startups & SMEs", "First HR setup: policies, formats, payroll basics and hiring discipline."),
 ("trending", "Growing Businesses", "Scalable systems that keep HR in order as headcount and locations grow."),
]
WHY = [
 ("check", "Practical", "We build what your team can actually run day to day, not shelf-ware."),
 ("cog", "Process-led", "Clear steps, owners and records behind every HR activity."),
 ("layers", "Scalable", "Systems designed to hold up as you add people, sites and entities."),
 ("heart", "People-focused", "Fair, clear practices that employees understand and trust."),
 ("chart", "Data-aware", "MIS and reports that turn HR records into decisions."),
 ("target", "Business-minded", "Every recommendation is tied to cost, risk and productivity."),
]
PRODUCTS = [
 ("Employee Joining Kit", "Joining forms, checklists and letters to onboard every new hire consistently."),
 ("Leave & Attendance Pack", "Leave policy format, trackers and monthly attendance review sheets."),
 ("Recruitment Tracker", "Requisition-to-offer tracker with status, source and cost fields."),
 ("Payroll MIS Toolkit", "Editable payroll summary and variance MIS formats in Excel."),
 ("HR Policy Pack", "Core HR policies in editable form, ready to adapt to your business."),
 ("Performance Management Toolkit", "Goal-setting, review forms and rating guides for appraisal cycles."),
 ("HR Audit Toolkit", "Checklists to self-review documentation and statutory compliance."),
 ("HR SOP Pack", "Standard operating procedures for common HR processes."),
]
FREE = ["HR Daily Checklist", "Employee Information Form", "Interview Evaluation Form", "Exit Interview Form",
        "Monthly HR MIS Checklist", "Payroll Pre-processing Checklist", "Recruitment Tracker", "Attendance Review Checklist"]
KNOW = [("cog", "HR Operations"), ("calendar", "Payroll & Compliance"), ("search", "Recruitment"),
        ("users", "People Management"), ("truck", "Logistics HR"), ("chart", "Excel & Analytics")]

def ph(label, h=None, cls=""):
    st = f' style="min-height:{h}px"' if h else ""
    return f'<div class="ph {cls}"{st}>{ic("image")}<span>Image placeholder<br><small>{label}</small></span></div>'

def wa(text, label="Chat on WhatsApp", cls="btn btn-wa"):
    return f'<a class="{cls}" href="#" data-wa="{text}">{ic("whatsapp")} {label}</a>'

def eyebrow(t): return f'<div class="eyebrow">{t}</div>'

def card(icon, t, d, href=None, cta="Learn more", extra="", cls="card"):
    more = f'<span class="more">{cta} {ic("arrow")}</span>' if href else ""
    inner = f'{extra}<h3>{ic(icon)}{t}</h3><p>{d}</p>{more}'
    return f'<a class="{cls}" href="{href}">{inner}</a>' if href else f'<div class="{cls}">{inner}</div>'

def cta_band(title="Have an HR or business requirement?", sub="Tell us what you need. We reply with a practical next step."):
    return f'''<section class="sec"><div class="container"><div class="cta"><div><h2>{title}</h2><p>{sub}</p></div>
<div class="btns" style="margin:0"><a class="btn btn-gold" href="contact.html">Request a Consultation {ic("arrow")}</a>{wa("Hello Noventra, I would like to request a consultation.")}</div></div></div></section>'''

def header(active):
    items = ""
    for href, label in NAV:
        a = " active" if href == active else ""
        if label == "Services":
            subs = "".join(f'<a href="services.html#{slug(s[1])}">{s[1]}</a>' for s in SERVICES)
            subs += '<a href="free-resources.html">Free Resources</a>'
            items += f'<li class="has-sub"><a class="l{a}" href="{href}">{label} {ic("chev")}</a><div class="sub">{subs}</div></li>'
        else:
            items += f'<li><a class="l{a}" href="{href}">{label}</a></li>'
    return f'''<header class="site-header"><div class="container hdr">
<a class="logo" href="index.html" aria-label="Noventra Corporate Services home"><img src="assets/img/logo.svg{V}" alt="Noventra Corporate Services" width="180" height="44"></a>
<button class="menu-btn" id="menu-btn" aria-label="Toggle menu" aria-expanded="false" aria-controls="nav">{ic("menu")}</button>
<nav class="nav" id="nav" aria-label="Main"><ul>{items}</ul><a class="btn btn-primary btn-sm" href="contact.html">Book a Consultation {ic("arrow")}</a></nav>
</div></header>'''

def footer():
    return f'''<footer class="footer"><div class="container"><div class="foot-grid">
<div><span class="logo-w"><img src="assets/img/logo.svg{V}" alt="Noventra Corporate Services"></span>
<p><b style="color:#fff">People • Process • Performance</b><br>HR &amp; Business Consulting for growing organisations.</p></div>
<div><h4>Quick Links</h4><ul><li><a href="services.html">Services</a></li><li><a href="hr-store.html">HR Store</a></li><li><a href="free-resources.html">Free Resources</a></li><li><a href="knowledge-centre.html">Knowledge Centre</a></li><li><a href="industries.html">Industries</a></li></ul></div>
<div><h4>Company</h4><ul><li><a href="about.html">About Us</a></li><li><a href="why-noventra.html">Why Noventra</a></li><li><a href="careers.html">Careers</a></li><li><a href="contact.html">Book Consultation</a></li></ul></div>
<div><h4>Get in touch</h4><ul><li><a href="mailto:{EMAIL}">{ic("mail")} {EMAIL}</a></li><li><a href="#" data-wa="Hello Noventra, I would like to discuss a requirement.">{ic("whatsapp")} WhatsApp us</a></li></ul></div>
</div><div class="copy">© <span class="yr">2026</span> Noventra Corporate Services. All rights reserved.</div></div></footer>
<a class="wa-float" href="#" data-wa="Hello Noventra, I would like to discuss a requirement." aria-label="Chat on WhatsApp">{ic("whatsapp","")}</a>'''

def page(fname, title, desc, active, body):
    html = f'''<!DOCTYPE html>
<html lang="en-IN"><head><script>document.documentElement.className+=' js'</script><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Noventra Corporate Services</title><meta name="description" content="{desc}">
<link rel="icon" href="assets/img/favicon.svg{V}" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="assets/css/style.css{V}">
</head><body>{SPRITE}
{header(active)}
<main>{body}</main>
{footer()}
<script src="assets/js/main.js{V}"></script></body></html>'''
    open(fname, "w", encoding="utf-8").write(html)

def phero(crumb, h, p):
    return f'<section class="page-hero"><div class="container"><div class="crumb"><a href="index.html">Home</a> / {crumb}</div>{eyebrow("People • Process • Performance")}<h1>{h}</h1><p>{p}</p></div></section>'

# ---------------- HOME ----------------
stats = [("users", "500+", "HR Processes Implemented"), ("building", "100+", "Businesses Supported"),
         ("layers", "10+", "Industries Served"), ("calendar", "5+ Years", "Of HR &amp; Business Consulting")]
home = f'''<section class="hero"><div class="container hero-in"><div class="hero-copy">{eyebrow("People • Process • Performance")}
<h1>Build a Stronger, More Productive Workforce</h1>
<p class="lead">HR consulting, implementation and operational support to help businesses manage people, processes, compliance and performance, more effectively.</p>
<div class="btns"><a class="btn btn-primary" href="contact.html">Book a Consultation {ic("arrow")}</a><a class="btn btn-outline" href="services.html">Explore Our Services</a></div></div>
<div class="hero-vis">{ph("Hero photo, 900×700 (team collaborating at a laptop)")}
<div class="float-card"><h3>{ic("chart")}From HR Setup to Business Impact</h3><ul>
<li>{ic("check")}Structured HR Systems</li><li>{ic("check")}Better Workforce Control</li><li>{ic("check")}Compliance &amp; Risk Handling</li><li>{ic("check")}Higher Productivity</li></ul></div></div></div></section>
<section class="stats"><div class="container stats-in">{"".join(f'<div class="stat">{ic(i)}<div><b>{n}</b><span>{l}</span></div></div>' for i,n,l in stats)}</div></section>

<section class="sec"><div class="container"><div class="sec-head">{eyebrow("Our Services")}<h2>End-to-End HR &amp; Business Consulting</h2><p>Practical solutions to build structured, compliant and high-performing organisations.</p></div>
<div class="grid g3">{"".join(card(i,t,d,"services.html","Details") for i,t,d in SERVICES)}</div></div></section>

<section class="sec alt"><div class="container split"><div>{eyebrow("Why Noventra")}<h2>Practical solutions. Clear processes. Business focus.</h2>
<p style="margin:12px 0 18px">We work alongside your team to simplify HR, put processes on paper, and keep them running.</p>
<ul class="ticks"><li>{ic("check")}Focused on implementation and measurable outcomes</li><li>{ic("check")}Documentation and formats you own and can edit</li><li>{ic("check")}Support that scales from a first hire to multiple sites</li></ul>
<div class="btns"><a class="btn btn-primary" href="why-noventra.html">See how we work {ic("arrow")}</a></div></div>{ph("Team or office photo, 800×560", 340)}</div></section>

<section class="sec"><div class="container"><div class="sec-head center">{eyebrow("How we work")}<h2>Understand, simplify, implement and measure</h2></div>
<div class="grid g4 steps">
<div class="step"><h3>Understand</h3><p>We study how your people and processes work today, and where they leak time or risk.</p></div>
<div class="step"><h3>Simplify</h3><p>We cut the process down to the steps that matter, with clear owners.</p></div>
<div class="step"><h3>Implement</h3><p>We set up policies, formats, trackers and training so your team can run it.</p></div>
<div class="step"><h3>Measure</h3><p>MIS and reviews show what is working, and what needs the next fix.</p></div></div></div></section>

<section class="sec alt"><div class="container"><div class="sec-head">{eyebrow("Industries")}<h2>Industries We Serve</h2><p>HR and business support tailored for workforce-intensive and growing businesses.</p></div>
<div class="grid g4 ind-g">{"".join(card(i,t,"",None,cls="card ind") for i,t,_ in INDUSTRIES)}</div>
<div class="btns"><a class="btn btn-outline" href="industries.html">All industries {ic("arrow")}</a></div></div></section>

<section class="sec"><div class="container split">{ph("HR Store preview, 800×560", 340)}<div>{eyebrow("Digital HR Resources")}<h2>HR Store + Free Resources</h2>
<p style="margin:12px 0">Practical editable formats, checklists and management tools you can start using today.</p>
<ul class="ticks"><li>{ic("cart")}Ready-to-use HR templates, policies and trackers</li><li>{ic("download")}Free checklists and forms for everyday HR work</li></ul>
<div class="btns"><a class="btn btn-primary" href="hr-store.html">Visit HR Store {ic("arrow")}</a><a class="btn btn-outline" href="free-resources.html">Free Resources</a></div></div></div></section>

<section class="sec alt"><div class="container"><div class="sec-head">{eyebrow("Knowledge Centre")}<h2>HR knowledge for better decisions</h2></div>
<div class="grid g3">{"".join(card(i,t,"Practical articles and guidance coming soon.","knowledge-centre.html","Explore") for i,t in KNOW[:3])}</div></div></section>
{cta_band()}'''
page("index.html", "HR &amp; Business Consulting", "Practical HR consulting, recruitment, payroll, compliance and business process support for growing organisations.", "index.html", home)

# ---------------- ABOUT ----------------
about = phero("About Us", "People. Process. Performance.", "Noventra Corporate Services is a practical HR and business consulting partner for organisations seeking stronger people practices and better operational discipline.") + f'''
<section class="sec"><div class="container split">{ph("About photo, 800×600", 360)}<div>{eyebrow("Who we are")}<h2>Consulting that stays useful after the meeting ends</h2>
<p style="margin-top:12px">We help owners and HR teams put structure around people work: clear processes, written policies, accurate records and reports that support decisions.</p>
<ul class="ticks" style="margin-top:14px"><li>{ic("check")}HR operations, recruitment, payroll, documentation, compliance and analytics</li><li>{ic("check")}Support for startups, SMEs and established operations</li></ul></div></div></section>
<section class="sec alt"><div class="container"><div class="grid g3">
{card("target","Our Approach","Understand, simplify, implement and measure.")}
{card("layers","Our Focus","HR operations, recruitment, payroll, documentation, compliance and analytics.")}
{card("heart","Our Promise","Professional, practical and scalable support.")}</div></div></section>
{cta_band("Let’s talk about your people and processes")}'''
page("about.html", "About Us", "Noventra is a practical HR and business consulting partner.", "about.html", about)

# ---------------- SERVICES ----------------
svc = phero("Services", "HR &amp; Business Solutions", "Structured support, documentation and implementation, matched to your business requirements.") + f'''
<section class="sec"><div class="container"><div class="grid g3">{"".join(f'<div class="card" id="{slug(t)}"><h3>{ic(i)}{t}</h3><p>{d}</p><a class="btn btn-outline btn-sm" style="align-self:flex-start" href="#" data-wa="Hello Noventra, I would like to discuss: {t}">Discuss Requirement {ic("arrow")}</a></div>' for i,t,d in SERVICES)}</div></div></section>
{cta_band()}'''
page("services.html", "Services", "HR consulting, recruitment, payroll, compliance, analytics, training and business process consulting.", "services.html", svc)

# ---------------- INDUSTRIES ----------------
ind = phero("Industries", "Solutions adaptable to different operating environments.", "People, process and operational HR support tailored to industry realities.") + f'''
<section class="sec"><div class="container"><div class="grid g2">{"".join(card(i,t,d) for i,t,d in INDUSTRIES)}</div></div></section>{cta_band("Don’t see your industry?","We adapt our approach to your operating environment. Tell us about it.")}'''
page("industries.html", "Industries", "HR and business support for logistics, manufacturing, retail, IT, trading, services and growing businesses.", "industries.html", ind)

# ---------------- WHY ----------------
why = phero("Why Noventra", "Practical solutions. Clear processes. Business focus.", "Six principles that shape every engagement.") + f'''
<section class="sec"><div class="container"><div class="grid g3">{"".join(card(i,t,d) for i,t,d in WHY)}</div></div></section>{cta_band()}'''
page("why-noventra.html", "Why Noventra", "Practical, process-led, scalable, people-focused, data-aware and business-minded HR consulting.", "", why)

# ---------------- HR STORE ----------------
store = phero("HR Store", "Ready-to-use HR formats and management tools", "Editable HR resources designed for practical business use.") + f'''
<section class="sec"><div class="container"><div class="card hl" style="margin-bottom:26px"><h3>{ic("cart")}Store status: catalogue and enquiry flow are live</h3><p>Order any product through an enquiry. Online payment and automated delivery will be connected in a later upgrade.</p></div>
<div class="grid g4">{"".join(f'<div class="card">{ph("Product image, 400×260",110,"thumb")}<span class="tag">Editable</span><h3>{t}</h3><p>{d}</p><a class="btn btn-primary btn-sm" style="align-self:flex-start" href="#" data-wa="Hello Noventra, I would like to request this product: {t}">{ic("whatsapp")} Request Product</a></div>' for t,d in PRODUCTS)}</div></div></section>{cta_band("Need something custom?","We can adapt any format to your policies and workflow.")}'''
page("hr-store.html", "HR Store", "Editable HR templates, policy packs, trackers and toolkits.", "hr-store.html", store)

# ---------------- FREE ----------------
free = phero("Free Resources", "Practical HR tools for everyday work", "Free resources from the Noventra library.") + f'''
<section class="sec"><div class="container"><div class="grid g4">{"".join(f'<div class="card"><span class="tag">Free</span><h3>{ic("clipboard")}{t}</h3><p>Free resource in the Noventra library.</p><a class="btn btn-outline btn-sm" style="align-self:flex-start" href="#" data-wa="Hello Noventra, please share access to: {t}">{ic("download")} Request Access</a></div>' for t in FREE)}</div></div></section>{cta_band()}'''
page("free-resources.html", "Free Resources", "Free HR checklists, forms and trackers.", "", free)

# ---------------- KNOWLEDGE ----------------
kc = phero("Knowledge Centre", "HR knowledge for better decisions", "Practical articles and guidance will be added to this knowledge section.") + f'''
<section class="sec"><div class="container"><div class="grid g3">{"".join(card(i,t,"Practical articles and guidance coming soon.",extra='<span class="tag">Coming soon</span>') for i,t in KNOW)}</div></div></section>{cta_band("Want a topic covered?","Tell us which HR question you would like answered first.")}'''
page("knowledge-centre.html", "Knowledge Centre", "HR operations, payroll, recruitment, people management, logistics HR and Excel analytics.", "knowledge-centre.html", kc)

# ---------------- CAREERS ----------------
car = phero("Careers", "Work with Noventra", "For career and associate enquiries, contact us.") + f'''
<section class="sec"><div class="container split"><div>{eyebrow("Join us")}<h2>Career and associate enquiries</h2><p style="margin:12px 0">Send your CV and a short note on the work you do. We will get back to you when there is a suitable fit.</p>
<div class="btns"><a class="btn btn-primary" href="mailto:{EMAIL}?subject=CV%20%2F%20Enquiry">{ic("mail")} Send CV / Enquiry</a>{wa("Hello Noventra, I would like to make a career enquiry.")}</div></div>{ph("Team photo, 800×560", 320)}</div></section>'''
page("careers.html", "Careers", "Career and associate enquiries at Noventra.", "", car)

# ---------------- CONTACT ----------------
opts = "".join(f"<option>{o}</option>" for o in ["HR Consulting", "Recruitment", "Payroll", "Documentation", "Compliance", "Training", "Business Consulting", "Other"])
con = phero("Contact Us", "Let’s discuss your requirement.", "Enquiries on HR consulting, recruitment, payroll, documentation, compliance, training and business consulting.") + f'''
<section class="sec"><div class="container split" style="align-items:start"><div>
<h2 style="margin-bottom:14px">Business Enquiries</h2>
<div class="info">{ic("mail")}<div><b>Email</b><a href="mailto:{EMAIL}">{EMAIL}</a></div></div>
<div class="info">{ic("whatsapp")}<div><b>WhatsApp</b><a href="#" data-wa="Hello Noventra, I would like to discuss a requirement.">Start a chat</a></div></div>
<div class="info">{ic("phone")}<div><b>Phone</b>+91 99999 99999 (placeholder)</div></div>
<div class="info">{ic("pin")}<div><b>Office</b>Address placeholder</div></div></div>
<form class="form" id="enquiry-form"><label>Your name<input name="name" required autocomplete="name"></label>
<label>Email address<input type="email" name="email" required autocomplete="email"></label>
<label>Phone / WhatsApp<input type="tel" name="phone" required autocomplete="tel"></label>
<label>Enquiry area<select name="area" required><option value="">Select</option>{opts}</select></label>
<label>Message<textarea name="message" rows="4"></textarea></label>
<button class="btn btn-wa" type="submit">{ic("whatsapp")} Submit Enquiry via WhatsApp</button><p id="form-note" role="status"></p></form></div></section>'''
page("contact.html", "Contact Us", "Contact Noventra Corporate Services.", "contact.html", con)
print("built")
