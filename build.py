#!/usr/bin/env python3
"""Generates the Noventra static site.  Run:  python3 build.py

Everything editable lives in the CONFIG and CONTENT blocks below. Bump VERSION to bust caches.
Outputs: *.html, sitemap.xml, robots.txt, data/products.json, assets/img/*.svg (branded visuals).
"""
import re, html, json, os, datetime
from urllib.parse import quote

# ======================= CONFIG =======================
VERSION = "1.4.2"
V = f"?v={VERSION}"
SITE = "https://noventracorporate.co.in/"
BUILD_DATE = "2026-12-09"
EMAIL = "info@noventracorporate.co.in"
EMAIL2 = "noventracorporateservices@gmail.com"
PHONES = [("+917400219180", "74002 19180"), ("+917400429513", "74004 29513")]
WA_NUMBER = "917400219180"
WA_DEFAULT = "Hi Noventra, I would like to discuss an HR requirement."
LOCATION = "Thane, Maharashtra"
ADDRESS_FULL = ""            # TODO: full office address, when supplied (shown on Contact page + schema)
GA_ID = ""                   # TODO: GA4 Measurement ID, e.g. "G-XXXXXXXXXX" (no tracking is loaded while empty)
GSC_TOKEN = ""               # TODO: Search Console "google-site-verification" meta content (optional if verified via DNS)
FORM_ENDPOINT = "https://formsubmit.co/ajax/" + EMAIL   # swap for any form backend; see README
STORE_API = "https://noventra-corporate-website.obserwebsolutions.workers.dev"              # URL of the store backend (see backend/README.md). Empty = enquiry-only store.
CTA_TEXT = "Book a Free 20-Minute HR Discovery Call"
CTA_HREF = "contact.html#discovery-call"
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

# ======================= HELPERS =======================
def slug(t): return re.sub(r"[^a-z0-9]+", "-", html.unescape(t).lower()).strip("-")
def esc(t): return html.escape(t, quote=True)
def ic(n, cls=""): return f'<svg class="ic {cls}" aria-hidden="true"><use href="#i-{n}"/></svg>'
def eyebrow(t): return f'<div class="eyebrow">{t}</div>'

def wa_url(text=WA_DEFAULT): return "https://wa.me/" + WA_NUMBER + "?text=" + quote(text, safe="")
def wa(text=WA_DEFAULT, label="Chat on WhatsApp", cls="btn btn-wa"):
    return f'<a class="{cls}" href="{esc(wa_url(text))}" target="_blank" rel="noopener">{ic("whatsapp")} {label}</a>'

def img(src, alt, w, h, lazy=True, cls=""):
    l = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    return f'<img class="{cls}" src="assets/img/{src}{V}" alt="{esc(alt)}" width="{w}" height="{h}"{l}>'
def fig(src, alt, w=800, h=560, cls=""): return f'<figure class="fig {cls}">{img(src, alt, w, h)}</figure>'

# ======================= CONTENT (edit here) =======================
NAV = [("index.html", "Home"), ("about.html", "About"), ("services.html", "Services"), ("hr-store.html", "HR Store"),
       ("knowledge-centre.html", "Knowledge Centre"), ("industries.html", "Industries"), ("contact.html", "Contact")]

SERVICES = [  # icon, name, description, optional bullet list
 ("users", "HR Consulting", "Set up and improve HR processes, policies, SOPs and employee management systems.", []),
 ("search", "Recruitment &amp; Staffing", "Support with talent acquisition, hiring workflows and recruitment tracking.", []),
 ("calendar", "Payroll Support", "Payroll verification, attendance tracking, leave management and related controls.", []),
 ("file", "HR Documentation &amp; SOPs", "Offer letters, policies, handbooks and SOPs written for how your business actually runs.", []),
 ("shield", "HR Audit &amp; Compliance", "Statutory compliance reviews, documentation checks and audit readiness.", []),
 ("chart", "HR Analytics &amp; MIS", "Reports, dashboards and Excel-based tools for better workforce visibility and decisions.", []),
 ("cap", "Corporate Training", "Improve employee capabilities, leadership and workplace effectiveness.", []),
 ("layers", "Business Process Consulting", "Streamline operational workflows and internal management processes.", []),
 ("briefcase", "Contractor &amp; Vendor Management Support",
  "Organised records and documentation for the contractors and vendors who work with your business.",
  ["Contractor onboarding records", "Compliance documentation", "Process support only"]),
]

INDUSTRIES = [
 ("truck", "Logistics &amp; Supply Chain", "Workforce planning, driver and warehouse HR, attendance and shift-linked payroll."),
 ("factory", "Manufacturing", "Contract labour compliance, shop-floor attendance, wage structures and statutory records."),
 ("store", "Retail", "Multi-outlet hiring, roster and attendance control, incentive and payroll support."),
 ("laptop", "IT &amp; Technology", "Talent pipelines, onboarding, policy frameworks and performance cycles."),
 ("box", "Export &amp; Trading", "Lean HR operations, documentation and compliance for fast-moving teams."),
 ("briefcase", "Professional Services", "Engagement-linked HR processes, role clarity and people analytics."),
 ("rocket", "Startups &amp; SMEs", "First HR setup: policies, formats, payroll basics and hiring discipline."),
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

# --- Homepage "Core strengths" (replaces the old statistics band) ---
STRENGTHS = [
 ("calendar", "High-Accuracy Payroll Management", "Managing payroll operations for workforces of more than 5,000 employees, with a strong focus on accuracy, confidentiality and timely salary processing."),
 ("target", "On-Time Deliverables", "Efficient execution of HR and operational activities within agreed timelines, supported by structured processes and close coordination."),
 ("shield", "Fast &amp; Reliable Statutory Compliance Support", "Timely coordination and processing of statutory compliance activities, helping businesses maintain organised records and meet applicable deadlines."),
 ("file", "TDS &amp; GST Invoice Verification", "Careful verification of TDS-related records and GST invoices, with a focus on accuracy, documentation and financial compliance."),
 ("search", "Talent Acquisition for Long-Term Stability", "Identifying and hiring capable candidates who match business requirements, role expectations and organisational culture, with the aim of improving employee retention and workforce stability."),
 ("cog", "Process Improvement &amp; HR Operations", "Building structured HR processes, strengthening documentation and improving operational efficiency through practical business understanding."),
]
STRENGTH_7 = ("chart", "Business Improvement Through Trackers &amp; MIS",
 "Helping businesses improve operational control, accountability and performance through customised trackers, MIS reports and management dashboards.",
 [("Performance Tracking", "Monitor daily, weekly and monthly business activities against defined targets."),
  ("HR &amp; Payroll Trackers", "Track employee records, attendance, payroll inputs, leave, recruitment and employee movements."),
  ("Compliance Trackers", "Monitor statutory due dates, documentation, pending actions and completion status."),
  ("Recruitment Trackers", "Track vacancies, candidate pipelines, interview progress, selection and joining status."),
  ("Finance &amp; Invoice Trackers", "Monitor invoice verification, TDS/GST documentation and pending approvals."),
  ("Management MIS", "Convert operational data into clear reports and dashboards to support faster, informed decisions."),
  ("Action &amp; Follow-up Tracking", "Identify delays, assign responsibility and monitor corrective actions until closure.")])
PROMISE = ("Transform scattered information into structured tracking systems that help management identify gaps, improve productivity, "
           "reduce delays and make better business decisions.")
PROMISE_TAG = "From Data to Decisions — Track Better, Manage Smarter, Improve Faster."

# --- HR MIS & Dashboards (5 dashboards + 1 tracker). Replace captions / screens when supplied. ---
DASHBOARDS = [  # file stem, name, caption
 ("hr-mis", "HR MIS Report", "Headcount, joiners, leavers and attrition in one monthly management view."),
 ("payroll", "Payroll Dashboard", "Payroll inputs, variances and salary-processing status at a glance."),
 ("attendance", "Attendance &amp; Leave Dashboard", "Attendance, leave balances and exceptions tracked by team and site."),
 ("recruitment", "Recruitment Dashboard", "Vacancies, candidate pipeline, interviews and joining status."),
 ("compliance", "Compliance Dashboard", "Statutory due dates, pending actions and completion status."),
]
TRACKER = ("tracker", "Action &amp; Follow-up Tracker", "Delays, owners and corrective actions tracked until closure.")

# --- Leadership (placeholders until approved profiles + photos arrive) ---
LEADERS = [
 ("Founder name", "Founder &amp; Principal Consultant", "Approved profile to be added."),
 ("Leadership team member", "Designation", "Approved profile to be added."),
]
WHO_WE_WORK_WITH = "Growing businesses and workforce-intensive organisations across logistics, manufacturing, retail, IT, trading and professional services."
TESTIMONIAL = ("Client testimonial and results summary to be added.", "Client name, designation, company")

# --- HR Store plans (enquiry-based; ids are permanent) ---
# Set False to hide prices and monthly download limits.
SHOW_PRICES = True
# id, name, last resource number, monthly price (INR), monthly downloads, summary, description
PLANS = [
 ("HRP-001", "HR Smart", 58, 149, 12, "Core HR documents, from recruitment and joining to payroll, policies and exit.",
  "For small teams putting the HR basics in order. It covers the employee journey from job description to exit, with attendance, leave and payroll formats, HR policies and SOPs, dashboards and calculators."),
 ("HRP-002", "HR Plus", 120, 239, 20, "Everything in HR Smart, plus employee administration forms, registers and trackers.",
  "For businesses that need complete employee records. It adds forms, checklists, registers and trackers for employee files, probation, manpower planning, helpdesk, engagement and training."),
 ("HRP-003", "HR Growth", 199, 399, 35, "Everything in HR Plus, plus wider HR operations and a manufacturing toolkit.",
  "For growing and factory-based businesses. It adds HR operations and payroll formats and a manufacturing toolkit for shifts, contract labour, wage and overtime registers, safety and factory reporting."),
 ("HRP-004", "HR Professional", 238, 455, 50, "Everything in HR Growth, plus a corporate HR toolkit for management reporting.",
  "For HR teams reporting to management. It adds corporate MIS and dashboards, policies, budgets, performance and succession planning, and approval and clearance formats."),
 ("HRP-005", "HR Premium", 289, 599, 75, "The full catalogue, including the textile and jewellery toolkits.",
  "For businesses that want every resource in one plan. It adds toolkits for textile and jewellery operations, covering manpower, attendance, incentives, payroll checks, safety and compliance."),
]
CATALOGUE = json.load(open("data/catalogue.json", encoding="utf-8"))  # code, title (null = unconfirmed), category, type
TYPE_NOTES = [("Self-Customizable", "Editable formats you adapt yourself"), ("Portal Generated", "Generated for you from your details"),
              ("Noventra Customization", "Customised by Noventra as a separate service"), ("Limited", "Shared with restrictions")]

# --- Free resources: access = "form" (short form, emailed) or a file path under assets/ for direct download ---
RESOURCES = [  # id, title, what it is, format, access
 ("FR-01", "HR Daily Checklist", "A one-page list of the HR tasks to review each working day.", "PDF", "form"),
 ("FR-02", "Employee Information Form", "A standard form to capture joining details and records for each employee.", "Word (.docx)", "form"),
 ("FR-03", "Interview Evaluation Form", "A scorecard to rate candidates consistently against the same criteria.", "Word (.docx)", "form"),
 ("FR-04", "Exit Interview Form", "Structured questions to capture feedback and reasons when an employee leaves.", "Word (.docx)", "form"),
 ("FR-05", "Monthly HR MIS Checklist", "A checklist of the reports and checks to close the month in HR.", "Excel (.xlsx)", "form"),
 ("FR-06", "Payroll Pre-processing Checklist", "Checks to complete before payroll is run, to avoid avoidable errors.", "PDF", "form"),
 ("FR-07", "Recruitment Tracker", "A simple tracker for vacancies, candidates, interviews and joining status.", "Excel (.xlsx)", "form"),
 ("FR-08", "Attendance Review Checklist", "A monthly checklist to review attendance and leave before payroll inputs.", "PDF", "form"),
]

KNOW_CATS = ["HR Operations", "Payroll &amp; Compliance", "Recruitment"]
KNOW_ICON = {"HR Operations": "cog", "Payroll &amp; Compliance": "calendar", "Recruitment": "search"}
SIZES = ["1–10 employees", "11–50 employees", "51–200 employees", "201–500 employees", "501–1,000 employees", "1,000+ employees"]

# ======================= KNOWLEDGE CENTRE ARTICLES (starter drafts; replace with supplied articles) =======================
NOTE = '<p class="note"><b>Note:</b> This article is general guidance for business and HR teams. Statutory rates, due dates and rules change, so confirm against current government notifications or with your professional adviser before acting.</p>'
ARTICLES = [
 dict(slug="employee-onboarding-checklist", cat="HR Operations", title="A Practical Employee Onboarding Checklist for Growing Businesses",
  desc="A step-by-step onboarding checklist covering documents, day one, the first week and the first 30 days, with the records worth keeping on file.",
  body="""<p>Good onboarding is mostly consistency. When every new hire goes through the same steps, nothing gets missed and the file is complete from day one. Use the checklist below as a starting point and adapt it to your business.</p>
<h2>Before the joining date</h2>
<ul><li>Issue the offer letter and keep a signed copy.</li><li>Collect identity, address, education and previous-employment documents.</li><li>Collect bank details and statutory details needed for payroll set-up.</li><li>Confirm the reporting manager, workstation, access and tools.</li></ul>
<h2>Day one</h2>
<ul><li>Welcome, introductions and a walk through of the workplace.</li><li>Get the joining form, declarations and policy acknowledgements signed.</li><li>Brief on working hours, attendance and leave processes.</li></ul>
<h2>First week</h2>
<ul><li>Role expectations, key deliverables and how performance will be reviewed.</li><li>Training on the systems and processes the role uses.</li><li>Create the employee record in your HR tracker or HRMS.</li></ul>
<h2>First 30 days</h2>
<ul><li>A check-in conversation with the manager and HR.</li><li>Confirm that payroll inputs, attendance and leave are set up correctly.</li><li>Close any pending documents.</li></ul>
<h2>Records to keep on every employee file</h2>
<p>Signed offer or appointment letter, identity and address proof, qualification and experience documents, joining form, policy acknowledgements, and a dated checklist showing what was completed and by whom. A simple tracker with one row per joiner makes gaps visible at a glance."""
  "</p>"),
 dict(slug="monthly-hr-mis-reports", cat="HR Operations", title="Building an HR MIS: The Monthly Reports Every Business Should Track",
  desc="The core monthly HR MIS reports, what each one tells management, and how to keep them simple enough to be produced on time.",
  body="""<p>An HR MIS does not need to be complicated. A short set of reports, produced on the same day every month, is more useful than a large dashboard nobody trusts. These are the reports most businesses should start with.</p>
<h2>Core monthly reports</h2>
<ul><li><b>Headcount:</b> by department, location and employment type, compared with the previous month.</li><li><b>Joiners and leavers:</b> who joined, who left, and the reason for leaving.</li><li><b>Attrition:</b> monthly and rolling 12-month attrition, split by team where useful.</li><li><b>Attendance and leave:</b> absenteeism, leave balances and exceptions.</li><li><b>Payroll summary:</b> payroll cost against the previous month, with variances explained.</li><li><b>Open positions:</b> vacancies, ageing and stage of hiring.</li><li><b>Compliance status:</b> due dates met, pending actions and owners.</li></ul>
<h2>Keeping it reliable</h2>
<ul><li>Fix the definitions once. For example, decide how attrition is calculated and use it every month.</li><li>Use one source for each number and avoid re-keying data.</li><li>Set a cut-off date and a reporting date, and stick to them.</li><li>Add a short commentary to every report: what changed and what action is needed.</li></ul>
<h2>From report to decision</h2>
<p>A report is only useful if someone acts on it. Review the MIS in a short monthly meeting, record the actions, and track them to closure in a follow-up tracker.</p>"""),
 dict(slug="contractor-vendor-records", cat="HR Operations", title="Contractor and Vendor Records: What to Keep on File",
  desc="A practical list of the onboarding records and compliance documents to maintain for contractors and vendors, and how to keep them current.",
  body="""<p>Businesses that work with contractors and vendors need a clean, current record for each one. Organised records make audits easier and help you see at a glance what is missing or due for renewal.</p>
<h2>Onboarding records</h2>
<ul><li>Contractor or vendor details, contact person and scope of work.</li><li>Signed agreement or work order, with start date and term.</li><li>Identity, registration and tax documents as applicable.</li><li>Bank details, verified before the first payment.</li></ul>
<h2>Compliance documentation</h2>
<ul><li>Registrations and licences relevant to the work, with validity dates.</li><li>Statutory payment proofs where applicable to the engagement.</li><li>Insurance or safety documents where the work requires them.</li><li>Invoices with supporting tax documentation.</li></ul>
<h2>Keeping records current</h2>
<ul><li>Maintain one tracker with a row per contractor or vendor and a column for each document.</li><li>Record expiry and renewal dates, and review them monthly.</li><li>Note pending items and the person responsible for closing them.</li></ul>
<p>Requirements differ by industry and by the nature of the engagement, so confirm what applies to your business with your adviser. Noventra supports the process side: onboarding records, documentation and tracking.</p>"""),
 dict(slug="payroll-pre-processing-checklist", cat="Payroll &amp; Compliance", title="Payroll Pre-Processing Checklist: Avoid Errors Before Salary Day",
  desc="Checks to complete before payroll is run: attendance cut-off, joiners and leavers, deductions, variance review and approvals.",
  body="""<p>Most payroll errors are input errors. A short pre-processing routine, run the same way each month, catches the majority before salaries are processed.</p>
<h2>Inputs to confirm</h2>
<ul><li><b>Attendance and leave:</b> cut-off date applied, exceptions approved, leave without pay marked.</li><li><b>Joiners:</b> joining dates, salary structure and bank details verified.</li><li><b>Leavers:</b> last working day, notice recovery and final settlement items noted.</li><li><b>Changes:</b> increments, promotions, transfers and bank-detail changes with approvals on file.</li><li><b>Variable pay:</b> incentives, overtime, arrears and reimbursements approved by the right person.</li><li><b>Deductions:</b> advances, loan instalments and other recoveries checked.</li></ul>
<h2>Checks after the first run</h2>
<ul><li>Compare total payroll cost with last month and explain every large variance.</li><li>Scan for zero or negative net pay and for duplicate bank accounts.</li><li>Check headcount in payroll against the HR headcount.</li><li>Review a sample of payslips against source inputs.</li></ul>
<h2>Approval and records</h2>
<p>Get a sign-off before releasing payment, and file the inputs, the approved payroll register and the bank file together for each month. A one-page checklist, signed each cycle, gives you a clear audit trail.</p>"""),
 dict(slug="statutory-compliance-calendar-basics", cat="Payroll &amp; Compliance", title="Statutory Compliance Calendar Basics: Staying on Top of Due Dates",
  desc="How to build a simple statutory compliance calendar for payroll-related obligations, with typical monthly, quarterly and annual rhythms.",
  body="""<p>Missed due dates usually come from not having one place that lists them. A compliance calendar, with an owner for each item, solves most of this.</p>
<h2>How to structure the calendar</h2>
<ul><li><b>Monthly:</b> provident fund and ESI contributions and returns where applicable, tax deducted at source on salaries and payments, and professional tax in states where it applies.</li><li><b>Quarterly:</b> TDS returns and related reconciliations.</li><li><b>Annual:</b> annual returns, registers, and year-end tax documentation.</li><li><b>As applicable:</b> licence renewals and contract labour related filings.</li></ul>
<h2>What each entry should carry</h2>
<ul><li>The obligation and the law or rule it comes from.</li><li>The due date and the internal target date, set a few days earlier.</li><li>The person responsible and the person who reviews.</li><li>Status, date completed and where the proof is stored.</li></ul>
<h2>Good habits</h2>
<ul><li>Review the calendar weekly and flag anything due in the next ten days.</li><li>File the challan, return acknowledgement or receipt the same day it is generated.</li><li>Keep a log of pending actions and track them until closed.</li></ul>
<p>Due dates, rates and applicability change and differ by state and by business, so verify against current notifications.</p>"""),
 dict(slug="recruitment-tracker-that-gets-used", cat="Recruitment", title="How to Run a Recruitment Tracker That Actually Gets Used",
  desc="The fields a recruitment tracker needs, how to keep it updated, and the weekly review that turns it into a hiring tool.",
  body="""<p>A recruitment tracker works when it is simple, shared and reviewed weekly. Too many columns and nobody updates it.</p>
<h2>Fields worth having</h2>
<ul><li>Requisition ID, role, department, location and hiring manager.</li><li>Date opened, target closing date and ageing in days.</li><li>Candidate name, source and current stage.</li><li>Interview dates and outcomes.</li><li>Offer status, offered compensation and expected joining date.</li><li>Joining status and the reason where a candidate drops out.</li></ul>
<h2>Keep it updated</h2>
<ul><li>Name one owner for the tracker.</li><li>Update it the same day a candidate moves to the next stage.</li><li>Use fixed stage names so counts are reliable.</li></ul>
<h2>The weekly review</h2>
<p>Spend fifteen minutes each week with hiring managers. Look at open roles by ageing, candidates stuck at a stage, offers awaiting response and joinings due. Agree actions with owners and dates.</p>
<h2>What to measure</h2>
<p>Time to fill, source of hire, offer-to-joining ratio and early attrition of new hires. Over time these show which sources and processes give you stable hires."""
  "</p>"),
 dict(slug="structured-interviews", cat="Recruitment", title="Structured Interviews: Evaluating Candidates Consistently",
  desc="How to run structured interviews with defined criteria, a common scorecard and a short debrief, so hiring decisions are consistent and defensible.",
  body="""<p>Unstructured interviews tend to reward likeability. A structured approach helps you compare candidates on the same basis and records why you made a decision.</p>
<h2>Before the interview</h2>
<ul><li>Agree four to six criteria for the role, such as role skills, problem solving, communication and fit with how the team works.</li><li>Prepare a few questions for each criterion and ask them of every candidate.</li><li>Brief the panel on who covers which criteria.</li></ul>
<h2>During the interview</h2>
<ul><li>Ask for specific examples of past work and what the candidate personally did.</li><li>Take notes on what was said instead of impressions.</li><li>Leave time for the candidate's questions.</li></ul>
<h2>The scorecard</h2>
<p>Use a simple scale, for example 1 to 5, with a one-line description of what each score means. Each interviewer scores independently before the debrief, which reduces the influence of the loudest voice.</p>
<h2>The debrief</h2>
<ul><li>Compare scores and discuss the gaps.</li><li>Record the decision and the main reasons.</li><li>Keep the scorecards with the candidate record.</li></ul>
<p>The same form can be used for every role with the criteria changed, which also makes your hiring easier to review later."""
  "</p>"),
]
for a in ARTICLES:
    a["file"] = f"article-{a['slug']}.html"

# ======================= BRANDED VISUALS (generated SVG; no stock photography) =======================
NAVY, NAVY_D, GOLD = "#0f2a7a", "#0a1d58", "#f2b705"
MARK = f'<path d="M4 50V14l12 0 14 22V14h10v36H28L14 28v22z" fill="#fff"/><path d="M22 50l22-30h12L34 50z" fill="{GOLD}"/>'

def svg_wrap(w, h, title, inner, bg=True):
    b = (f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{NAVY_D}"/><stop offset="1" stop-color="#1c46b8"/></linearGradient></defs>'
         f'<rect width="{w}" height="{h}" fill="url(#g)"/>') if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}">'
            f'<title>{esc(title)}</title>{b}{inner}</svg>')

def brand_art(kind):
    w, h = 800, 560
    o = f'<g transform="translate(40 36) scale(1.1)">{MARK}</g><text x="108" y="72" font-family="Segoe UI,Arial,sans-serif" font-size="22" font-weight="700" fill="#fff">Noventra</text>'
    o += f'<circle cx="700" cy="90" r="120" fill="{GOLD}" opacity=".16"/><circle cx="90" cy="520" r="150" fill="#fff" opacity=".06"/>'
    card = lambda x, y, cw, ch: f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="16" fill="#fff" opacity=".96"/>'
    if kind == "about":
        o += card(90, 150, 360, 250) + card(330, 250, 380, 230)
        o += "".join(f'<rect x="120" y="{185+i*34}" width="{240-i*30}" height="12" rx="6" fill="{NAVY}" opacity="{.8-i*.15}"/>' for i in range(5))
        o += "".join(f'<circle cx="{380+i*70}" cy="320" r="24" fill="{GOLD if i==1 else NAVY}" opacity=".9"/><rect x="{356+i*70}" y="356" width="48" height="60" rx="22" fill="{GOLD if i==1 else NAVY}" opacity=".9"/>' for i in range(4))
        o += f'<text x="360" y="455" font-family="Segoe UI,Arial,sans-serif" font-size="18" font-weight="700" fill="{NAVY}">People • Process • Performance</text>'
        t = "Noventra brand illustration: people, process and performance"
    elif kind == "process":
        xs = [110, 300, 490, 680]; names = ["Understand", "Simplify", "Implement", "Measure"]
        o += f'<path d="M{xs[0]} 300H{xs[-1]}" stroke="#fff" stroke-width="4" stroke-dasharray="10 8" opacity=".5"/>'
        for i, (x, n) in enumerate(zip(xs, names)):
            o += f'<circle cx="{x}" cy="300" r="46" fill="#fff"/><text x="{x}" y="312" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" font-size="34" font-weight="800" fill="{NAVY}">{i+1}</text>'
            o += f'<text x="{x}" y="388" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" font-size="20" font-weight="700" fill="#fff">{n}</text>'
        o += f'<circle cx="{xs[2]}" cy="300" r="52" fill="none" stroke="{GOLD}" stroke-width="5"/>'
        t = "Noventra process: understand, simplify, implement, measure"
    elif kind == "team":
        pts = [(400, 280), (230, 190), (570, 190), (200, 380), (600, 380), (400, 440)]
        o += "".join(f'<path d="M400 280L{x} {y}" stroke="#fff" stroke-width="3" opacity=".4"/>' for x, y in pts[1:])
        for i, (x, y) in enumerate(pts):
            c = GOLD if i == 0 else "#fff"; r = 44 if i == 0 else 34
            o += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/><circle cx="{x}" cy="{y-8}" r="{r*.3:.0f}" fill="{NAVY}"/><path d="M{x-r*.5:.0f} {y+r*.5:.0f}a{r*.5:.0f} {r*.4:.0f} 0 0 1 {r:.0f} 0z" fill="{NAVY}"/>'
        t = "Noventra team and associate network illustration"
    else:  # store
        for i in range(3):
            x = 150 + i * 150; y = 170 + i * 28
            o += card(x, y, 300, 260)
            o += f'<rect x="{x+24}" y="{y+26}" width="150" height="14" rx="7" fill="{NAVY}"/>' + "".join(
                f'<rect x="{x+24}" y="{y+62+j*30}" width="{240-j*35}" height="10" rx="5" fill="{NAVY}" opacity=".25"/>' for j in range(4))
        o += f'<rect x="440" y="150" width="180" height="40" rx="20" fill="{GOLD}"/><text x="530" y="176" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" font-size="17" font-weight="800" fill="{NAVY_D}">Editable formats</text>'
        t = "Noventra HR templates and toolkits"
    return svg_wrap(w, h, t, o), t

def dash_art(kind, title):
    w, h = 640, 400
    ff = 'font-family="Segoe UI,Arial,sans-serif"'
    o = f'<rect width="{w}" height="{h}" rx="14" fill="#f5f7fb"/><rect width="{w}" height="46" rx="14" fill="{NAVY}"/><rect y="30" width="{w}" height="16" fill="{NAVY}"/>'
    o += "".join(f'<circle cx="{22+i*18}" cy="23" r="5" fill="{c}"/>' for i, c in enumerate(["#ff6b6b", GOLD, "#4cd08a"]))
    o += f'<text x="90" y="29" {ff} font-size="15" font-weight="700" fill="#fff">{title}</text>'
    for i in range(3):
        x = 24 + i * 200
        o += f'<rect x="{x}" y="66" width="184" height="62" rx="10" fill="#fff" stroke="#e2e7f1"/><rect x="{x+14}" y="80" width="70" height="8" rx="4" fill="#9aa7c7"/><rect x="{x+14}" y="98" width="{70+i*14}" height="16" rx="5" fill="{GOLD if i==1 else NAVY}"/>'
    o += '<rect x="24" y="146" width="380" height="226" rx="10" fill="#fff" stroke="#e2e7f1"/><rect x="420" y="146" width="196" height="226" rx="10" fill="#fff" stroke="#e2e7f1"/>'
    hs = [60, 90, 70, 120, 100, 140, 110, 150]
    if kind in ("hr-mis", "attendance"):
        o += "".join(f'<rect x="{46+i*42}" y="{350-v}" width="26" height="{v}" rx="5" fill="{NAVY if i%2==0 else GOLD}"/>' for i, v in enumerate(hs))
    elif kind == "payroll":
        pts = " ".join(f"{46+i*50},{330-v*1.1:.0f}" for i, v in enumerate(hs))
        o += f'<polyline points="{pts}" fill="none" stroke="{NAVY}" stroke-width="4" stroke-linejoin="round"/>' + "".join(f'<circle cx="{46+i*50}" cy="{330-v*1.1:.0f}" r="5" fill="{GOLD}"/>' for i, v in enumerate(hs))
    elif kind == "recruitment":
        o += "".join(f'<rect x="{214-(240-i*55)/2:.0f}" y="{168+i*44}" width="{240-i*55}" height="32" rx="8" fill="{NAVY if i%2==0 else GOLD}" opacity="{1-i*.12:.2f}"/>' for i in range(4))
    else:  # compliance / tracker: table rows
        for i in range(6):
            y = 164 + i * 33
            o += f'<rect x="40" y="{y}" width="{180-i*8}" height="10" rx="5" fill="#9aa7c7"/><rect x="250" y="{y}" width="70" height="10" rx="5" fill="#cfd8ee"/><rect x="340" y="{y-4}" width="52" height="18" rx="9" fill="{"#4cd08a" if i%3 else GOLD}"/>'
    o += f'<circle cx="518" cy="259" r="62" fill="none" stroke="#e2e7f1" stroke-width="22"/><circle cx="518" cy="259" r="62" fill="none" stroke="{NAVY}" stroke-width="22" stroke-dasharray="250 400" transform="rotate(-90 518 259)"/><circle cx="518" cy="259" r="62" fill="none" stroke="{GOLD}" stroke-width="22" stroke-dasharray="70 400" stroke-dashoffset="-250" transform="rotate(-90 518 259)"/>'
    o += f'<text x="616" y="392" text-anchor="end" {ff} font-size="11" fill="#7d89a8">Sample layout</text>'
    return svg_wrap(w, h, f"{html.unescape(title)}: sample dashboard layout", o, bg=False)

def write_assets():
    os.makedirs("assets/img", exist_ok=True); os.makedirs("data", exist_ok=True)
    for k in ["about", "process", "team", "store"]:
        s, _ = brand_art(k); open(f"assets/img/brand-{k}.svg", "w", encoding="utf-8").write(s)
    for stem, name, _ in DASHBOARDS + [TRACKER]:
        open(f"assets/img/dash-{stem}.svg", "w", encoding="utf-8").write(dash_art(stem, name))

# ======================= COMPONENTS =======================
def tel_links(sep=" &nbsp;|&nbsp; "):
    return sep.join(f'<a href="tel:{n}">+91 {d}</a>' for n, d in PHONES)

def card(icon, t, d, href=None, cta="Learn more", extra="", cls="card", bullets=None):
    more = f'<span class="more">{cta} {ic("arrow")}</span>' if href else ""
    bl = ('<ul class="ticks sm">' + "".join(f'<li>{ic("check")}{b}</li>' for b in bullets) + "</ul>") if bullets else ""
    inner = f'{extra}<h3>{ic(icon)}{t}</h3><p>{d}</p>{bl}{more}'
    return f'<a class="{cls}" href="{href}">{inner}</a>' if href else f'<div class="{cls}">{inner}</div>'

def cta_band(title="Have an HR or business requirement?", sub="Tell us what you need. We reply with a practical next step."):
    return f'''<section class="sec"><div class="container"><div class="cta"><div><h2>{title}</h2><p>{sub}</p></div>
<div class="btns" style="margin:0"><a class="btn btn-gold" href="{CTA_HREF}">{CTA_TEXT} {ic("arrow")}</a>{wa()}</div></div></div></section>'''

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
<nav class="nav" id="nav" aria-label="Main"><ul>{items}</ul><a class="btn btn-primary btn-sm nav-cta" href="{CTA_HREF}">{CTA_TEXT} {ic("arrow")}</a></nav>
</div></header>'''

def footer():
    addr = f"{ADDRESS_FULL}<br>" if ADDRESS_FULL else ""
    return f'''<footer class="footer"><div class="container"><div class="foot-grid">
<div><span class="logo-w"><img src="assets/img/logo.svg{V}" alt="Noventra Corporate Services" width="150" height="37" loading="lazy"></span>
<p><b style="color:#fff">People • Process • Performance</b><br>HR &amp; Business Consulting for growing organisations in Thane, Mumbai and beyond.</p></div>
<div><h4>Quick Links</h4><ul><li><a href="services.html">Services</a></li><li><a href="hr-store.html">HR Store</a></li><li><a href="free-resources.html">Free Resources</a></li><li><a href="knowledge-centre.html">Knowledge Centre</a></li><li><a href="industries.html">Industries</a></li></ul></div>
<div><h4>Company</h4><ul><li><a href="about.html">About Us</a></li><li><a href="why-noventra.html">Why Noventra</a></li><li><a href="careers.html">Careers</a></li><li><a href="{CTA_HREF}">Free HR Discovery Call</a></li><li><a href="privacy-policy.html">Privacy Policy</a></li><li><a href="terms.html">Terms &amp; Conditions</a></li></ul></div>
<div><h4>Get in touch</h4><ul>
{"".join(f'<li><a href="tel:{n}">{ic("phone")} +91 {d}</a></li>' for n, d in PHONES)}
<li><a href="mailto:{EMAIL}">{ic("mail")} {EMAIL}</a></li><li><a href="mailto:{EMAIL2}">{ic("mail")} {EMAIL2}</a></li>
<li><a href="{esc(wa_url())}" target="_blank" rel="noopener">{ic("whatsapp")} WhatsApp us</a></li><li><span class="loc">{ic("pin")} {addr}{LOCATION}</span></li></ul></div>
</div><div class="copy"><span>© <span class="yr">2026</span> Noventra Corporate Services. All rights reserved.</span>
<span class="copy-links"><a href="privacy-policy.html">Privacy Policy</a><a href="terms.html">Terms</a><a href="{esc(wa_url())}" target="_blank" rel="noopener">WhatsApp</a></span></div></div></footer>
<a class="wa-float" href="{esc(wa_url())}" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">{ic("whatsapp")}</a>'''

def hidden(**kw): return "".join(f'<input type="hidden" name="{k}" value="{esc(v)}">' for k, v in kw.items())

def form_open(fid, subject, auto, source, ok_title, ok_text):
    return (f'<form class="form" id="{fid}" data-form data-ok-title="{esc(ok_title)}" data-ok-text="{esc(ok_text)}" novalidate>'
            + hidden(_subject=subject, _template="table", _captcha="false", _autoresponse=auto, form_source=source)
            + '<input type="text" name="_honey" tabindex="-1" autocomplete="off" style="display:none" aria-hidden="true">')

def form_close(btn_label):
    return (f'<button class="btn btn-primary" type="submit">{btn_label} {ic("arrow")}</button>'
            '<p class="form-note" role="status" aria-live="polite"></p>'
            '<p class="form-priv">By submitting you agree to be contacted about your enquiry. See our <a href="privacy-policy.html">Privacy Policy</a>.</p></form>')

AUTO = ("Thank you for contacting Noventra Corporate Services. We have received your enquiry and will get back to you shortly. "
        "If it is urgent, call +91 74002 19180 or WhatsApp us on https://wa.me/917400219180")

def enquiry_form(fid, source):
    sizes = "".join(f"<option>{s}</option>" for s in SIZES)
    return (form_open(fid, f"New enquiry: {CTA_TEXT}", AUTO, source, "Thank you. Your enquiry has been received.",
                      "You will also receive a confirmation email. We will contact you shortly to schedule your discovery call.")
     + '<div class="row2"><label>Your name<input name="name" required autocomplete="name"></label>'
       '<label>Company<input name="company" required autocomplete="organization"></label></div>'
     + f'<div class="row2"><label>Company size<select name="company_size" required><option value="">Select</option>{sizes}</select></label>'
       '<label>Phone / WhatsApp<input type="tel" name="phone" required autocomplete="tel" inputmode="tel"></label></div>'
       '<label>Email address<input type="email" name="email" required autocomplete="email"></label>'
       '<label>Your requirement<textarea name="requirement" rows="4" required placeholder="e.g. payroll support, compliance review, HR MIS dashboards"></textarea></label>'
     + form_close("Request my free discovery call"))

def phero(crumb, h, p):
    return f'<section class="page-hero"><div class="container"><div class="crumb"><a href="index.html">Home</a> / {crumb}</div>{eyebrow("People • Process • Performance")}<h1>{h}</h1><p>{p}</p></div></section>'

def head_extra():
    s = ""
    if GSC_TOKEN: s += f'<meta name="google-site-verification" content="{GSC_TOKEN}">'
    if GA_ID:
        s += (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>'
              f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{GA_ID}',{{anonymize_ip:true}});</script>")
    return s

SPRITE_ = SPRITE
PAGES = []   # (file, priority) for sitemap

def page(fname, title, desc, active, body, jsonld="", og_type="website", noindex=False):
    store_js = (f'<script src="https://checkout.razorpay.com/v1/checkout.js"></script><script src="assets/js/store.js{V}" data-api="{STORE_API}"></script>'
                if STORE_API and fname.startswith(("hr-store", "product-")) else "")
    url = SITE if fname == "index.html" else SITE + fname
    full_title = f"{title} | Noventra Corporate Services"
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    if not noindex: PAGES.append(fname)
    og = (f'<link rel="canonical" href="{url}"><meta property="og:type" content="{og_type}"><meta property="og:site_name" content="Noventra Corporate Services">'
          f'<meta property="og:locale" content="en_IN"><meta property="og:title" content="{esc(html.unescape(full_title))}"><meta property="og:description" content="{esc(desc)}">'
          f'<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}assets/img/og-image.png{V}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
          f'<meta property="og:image:alt" content="Noventra Corporate Services: People, Process, Performance">'
          f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(html.unescape(full_title))}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{SITE}assets/img/og-image.png{V}">')
    out = f'''<!DOCTYPE html>
<html lang="en-IN"><head><script>document.documentElement.className+=' js'</script><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{full_title}</title><meta name="description" content="{esc(desc)}">{robots}<meta name="theme-color" content="#0f2a7a">
{og}{head_extra()}
<link rel="icon" href="assets/img/favicon.svg{V}" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="assets/css/style.css{V}">{jsonld}
</head><body>{SPRITE_}
<a class="skip" href="#main">Skip to content</a>
{header(active)}
<main id="main">{body}</main>
{footer()}
<script src="assets/js/main.js{V}"></script>{store_js}</body></html>'''
    open(fname, "w", encoding="utf-8").write(out)

# ======================= HOME =======================
def dash_hero():
    src = "hero-hr-mis-dashboard.webp"
    alt = "Sample Noventra HR MIS dashboard with illustrative data: headcount, attrition, absenteeism, open positions, payroll, statutory status and management actions"
    return f'''<a class="hero-dash" href="assets/img/{src}{V}" target="_blank" rel="noopener" aria-label="Open the sample HR MIS dashboard at full size">{img(src, alt, 1594, 987, lazy=False)}</a>'''

def led_by():
    cards = "".join(f'<div class="leader sm" data-placeholder><div class="avatar" aria-hidden="true">{ic("users")}</div><div><b>{n}</b><span>{r}</span></div></div>' for n, r, _ in LEADERS)
    return f'''<section class="sec"><div class="container"><div class="led-by"><div>{eyebrow("Led by")}<h2>Experienced leadership you deal with directly</h2>
<p style="margin-top:10px">Meet the people behind Noventra on our <a class="tl" href="about.html#leadership">About page</a>.</p></div><div class="leaders">{cards}</div></div></div></section>'''

strength_cards = "".join(card(i, t, d, cls="card strength") for i, t, d in STRENGTHS)
s7 = STRENGTH_7
s7_items = "".join(f'<li>{ic("check")}<div><b>{t}:</b> {d}</div></li>' for t, d in s7[3])
home = f'''<section class="hero"><div class="container hero-in"><div class="hero-copy">{eyebrow("People • Process • Performance")}
<h1>Build a Stronger, More Productive Workforce</h1>
<p class="lead">HR consulting, implementation and operational support to help businesses manage people, processes, compliance and performance, more effectively.</p>
<div class="btns"><a class="btn btn-primary" href="{CTA_HREF}">{CTA_TEXT} {ic("arrow")}</a><a class="btn btn-outline" href="#hr-mis-dashboards">See our MIS dashboards</a></div></div>
<div class="hero-vis">{dash_hero()}</div></div></section>

<section class="sec strengths" id="core-strengths"><div class="container"><div class="sec-head">{eyebrow("Noventra Corporate Services")}
<h2>Experience That Delivers. Processes That Perform.</h2><p class="sub-h">Driving Business Growth Through People, Process &amp; Performance</p>
<p>Noventra Corporate Services helps businesses build efficient HR operations, strengthen compliance practices and improve workforce performance through practical, experience-driven solutions.</p></div>
<h3 class="band-h">Our core strengths</h3>
<div class="grid g3">{strength_cards}</div>
<div class="card strength wide"><h3>{ic(s7[0])}{s7[1]}</h3><p>{s7[2]}</p><ul class="ticks two">{s7_items}</ul></div>
<div class="promise"><div><h3>Our promise</h3><p>{PROMISE}</p></div><em>{PROMISE_TAG}</em></div></div></section>

<section class="sec alt"><div class="container"><div class="sec-head">{eyebrow("Our Services")}<h2>End-to-End HR &amp; Business Consulting</h2><p>Practical solutions to build structured, compliant and high-performing organisations.</p></div>
<div class="grid g3">{"".join(card(i, t, d, "services.html#" + slug(t), "Details") for i, t, d, _ in SERVICES)}</div></div></section>

<section class="sec" id="hr-mis-dashboards"><div class="container"><div class="sec-head">{eyebrow("HR MIS &amp; Dashboards")}<h2>See your people data the way management needs it</h2>
<p>Five branded dashboards and one follow-up tracker that turn HR and operational records into decisions. Layouts shown are samples; client screens are added as they are approved.</p></div>
<div class="grid g3 dash-g">{"".join(f'<figure class="dash-card">{img(f"dash-{s}.svg", f"{html.unescape(n)}: sample dashboard layout", 640, 400)}<figcaption><b>{n}</b><span>{c}</span></figcaption></figure>' for s, n, c in DASHBOARDS + [TRACKER])}</div>
<div class="btns"><a class="btn btn-primary" href="{CTA_HREF}">{CTA_TEXT} {ic("arrow")}</a></div></div></section>

<section class="sec alt"><div class="container split"><div>{eyebrow("Why Noventra")}<h2>Practical solutions. Clear processes. Business focus.</h2>
<p style="margin:12px 0 18px">We work alongside your team to simplify HR, put processes on paper, and keep them running.</p>
<ul class="ticks"><li>{ic("check")}Focused on implementation and measurable outcomes</li><li>{ic("check")}Documentation and formats you own and can edit</li><li>{ic("check")}Support that scales from a first hire to multiple sites</li></ul>
<div class="btns"><a class="btn btn-primary" href="why-noventra.html">See how we work {ic("arrow")}</a></div></div>{fig("brand-process.svg", "Noventra process: understand, simplify, implement, measure")}</div></section>

<section class="sec"><div class="container"><div class="sec-head center">{eyebrow("How we work")}<h2>Understand, simplify, implement and measure</h2></div>
<div class="grid g4 steps">
<div class="step"><h3>Understand</h3><p>We study how your people and processes work today, and where they leak time or risk.</p></div>
<div class="step"><h3>Simplify</h3><p>We cut the process down to the steps that matter, with clear owners.</p></div>
<div class="step"><h3>Implement</h3><p>We set up policies, formats, trackers and training so your team can run it.</p></div>
<div class="step"><h3>Measure</h3><p>MIS and reviews show what is working, and what needs the next fix.</p></div></div></div></section>

{led_by()}

<section class="sec alt"><div class="container"><div class="who"><div>{eyebrow("Who we work with")}<p class="who-line">{WHO_WE_WORK_WITH}</p></div>
<blockquote class="testi" data-placeholder>{ic("heart")}<p>{TESTIMONIAL[0]}</p><footer>{TESTIMONIAL[1]}</footer></blockquote></div></div></section>

<section class="sec"><div class="container"><div class="sec-head">{eyebrow("Industries")}<h2>Industries We Serve</h2><p>HR and business support tailored for workforce-intensive and growing businesses.</p></div>
<div class="grid g4 ind-g">{"".join(card(i, t, "", None, cls="card ind") for i, t, _ in INDUSTRIES)}</div>
<div class="btns"><a class="btn btn-outline" href="industries.html">All industries {ic("arrow")}</a></div></div></section>

<section class="sec alt"><div class="container split">{fig("brand-store.svg", "Noventra HR templates and toolkits")}<div>{eyebrow("Digital HR Resources")}<h2>HR Store + Free Resources</h2>
<p style="margin:12px 0">Practical editable formats, checklists and management tools you can start using today.</p>
<ul class="ticks"><li>{ic("cart")}Ready-to-use HR templates, policies and trackers</li><li>{ic("download")}Free checklists and forms for everyday HR work</li></ul>
<div class="btns"><a class="btn btn-primary" href="hr-store.html">Visit HR Store {ic("arrow")}</a><a class="btn btn-outline" href="free-resources.html">Free Resources</a></div></div></div></section>

<section class="sec"><div class="container"><div class="sec-head">{eyebrow("Knowledge Centre")}<h2>HR knowledge for better decisions</h2></div>
<div class="grid g3">{"".join(card(KNOW_ICON[a["cat"]], a["title"], a["desc"], a["file"], "Read article", extra=f'<span class="tag">{a["cat"]}</span>') for a in ARTICLES[:3])}</div>
<div class="btns"><a class="btn btn-outline" href="knowledge-centre.html">All articles {ic("arrow")}</a></div></div></section>

<section class="sec alt" id="enquiry"><div class="container split" style="align-items:start"><div>{eyebrow("Let’s talk")}<h2>{CTA_TEXT}</h2>
<p style="margin:12px 0 16px">Tell us about your business and what you want to improve. We will use the 20 minutes to understand your requirement and suggest a practical next step, with no obligation.</p>
<ul class="ticks"><li>{ic("check")}Share your requirement in under a minute</li><li>{ic("check")}Get a confirmation by email straight away</li><li>{ic("check")}Prefer to talk now? Call {tel_links()}</li></ul>
<div class="btns">{wa()}</div></div>{enquiry_form("home-enquiry", "Homepage")}</div></section>'''

org_ld = json.dumps({"@context": "https://schema.org", "@type": "ProfessionalService", "name": "Noventra Corporate Services", "url": SITE,
    "logo": SITE + "assets/img/logo.svg", "image": SITE + "assets/img/og-image.png", "email": EMAIL, "telephone": PHONES[0][0],
    "address": {"@type": "PostalAddress", "addressLocality": "Thane", "addressRegion": "Maharashtra", "addressCountry": "IN",
                **({"streetAddress": ADDRESS_FULL} if ADDRESS_FULL else {})},
    "areaServed": ["Thane", "Mumbai", "Maharashtra"],
    "description": "HR consulting, payroll support, statutory compliance, recruitment and MIS dashboards."}, ensure_ascii=False)
page("index.html", "HR Consulting in Thane &amp; Mumbai",
     "HR consulting in Thane & Mumbai: payroll support, statutory compliance, recruitment, HR MIS dashboards and contractor management. Book a free 20-minute HR discovery call.",
     "index.html", home, jsonld=f'<script type="application/ld+json">{org_ld}</script>')

# ======================= ABOUT =======================
leader_cards = "".join(f'<div class="leader" data-placeholder><div class="avatar" aria-hidden="true">{ic("users")}</div><h3>{n}</h3><span class="role">{r}</span><p>{t}</p></div>' for n, r, t in LEADERS)
about = phero("About Us", "People. Process. Performance.", "Noventra Corporate Services is a practical HR and business consulting partner for organisations in Thane, Mumbai and beyond seeking stronger people practices and better operational discipline.") + f'''
<section class="sec"><div class="container split">{fig("brand-about.svg", "Noventra: people, process and performance", cls="fig-about")}<div>{eyebrow("Who we are")}<h2>Consulting that stays useful after the meeting ends</h2>
<p style="margin-top:12px">We help owners and HR teams put structure around people work: clear processes, written policies, accurate records and reports that support decisions.</p>
<ul class="ticks" style="margin-top:14px"><li>{ic("check")}HR operations, recruitment, payroll, documentation, compliance and analytics</li><li>{ic("check")}Support for startups, SMEs and established operations</li></ul></div></div></section>
<section class="sec alt"><div class="container"><div class="grid g3">
{card("target", "Our Approach", "Understand, simplify, implement and measure.")}
{card("layers", "Our Focus", "HR operations, recruitment, payroll, documentation, compliance and analytics.")}
{card("heart", "Our Promise", "Professional, practical and scalable support.")}</div></div></section>
<section class="sec" id="leadership"><div class="container"><div class="sec-head">{eyebrow("Leadership")}<h2>Founder and leadership</h2><p>The people who lead Noventra and work with you directly.</p></div>
<div class="grid g2 leaders-g">{leader_cards}</div></div></section>
{cta_band("Let’s talk about your people and processes")}'''
page("about.html", "About Noventra: HR Consultants in Thane &amp; Mumbai",
     "About Noventra Corporate Services, a practical HR and business consulting partner in Thane serving businesses across Mumbai and Maharashtra.", "about.html", about)

# ======================= SERVICES =======================
svc_cards = "".join(
    f'<div class="card" id="{slug(t)}"><h3>{ic(i)}{t}</h3><p>{d}</p>'
    + (('<ul class="ticks sm">' + "".join(f'<li>{ic("check")}{b}</li>' for b in bl) + "</ul>") if bl else "")
    + f'<a class="btn btn-outline btn-sm" style="align-self:flex-start" href="{esc(wa_url("Hi Noventra, I would like to discuss: " + html.unescape(t)))}" target="_blank" rel="noopener">Discuss Requirement {ic("arrow")}</a></div>'
    for i, t, d, bl in SERVICES)
svc = phero("Services", "HR &amp; Business Solutions", "Nine structured services for businesses in Thane, Mumbai and beyond, matched to your requirements.") + f'''
<section class="sec"><div class="container"><div class="grid g3">{svc_cards}</div>
<div class="card hl" style="margin-top:26px"><h3>{ic("chart")}HR MIS &amp; Dashboards</h3><p>See the five dashboards and follow-up tracker we use to give management a clear view of people, payroll, recruitment and compliance.</p><a class="btn btn-primary btn-sm" style="align-self:flex-start" href="index.html#hr-mis-dashboards">View dashboards {ic("arrow")}</a></div></div></section>
{cta_band()}'''
page("services.html", "HR Services in Thane &amp; Mumbai: Payroll, Compliance, Recruitment",
     "HR consulting, recruitment, payroll support, compliance, MIS dashboards, training and contractor &amp; vendor management support for businesses in Thane and Mumbai.".replace("&amp;", "&"),
     "services.html", svc)

# ======================= INDUSTRIES =======================
ind = phero("Industries", "Solutions adaptable to different operating environments.", "People, process and operational HR support tailored to industry realities.") + f'''
<section class="sec"><div class="container"><div class="grid g2">{"".join(card(i, t, d) for i, t, d in INDUSTRIES)}</div></div></section>{cta_band("Don’t see your industry?", "We adapt our approach to your operating environment. Tell us about it.")}'''
page("industries.html", "HR Support for Industries in Thane &amp; Mumbai",
     "HR and business support for logistics, manufacturing, retail, IT, trading, professional services and growing businesses in Thane and Mumbai.", "industries.html", ind)

# ======================= WHY =======================
why = phero("Why Noventra", "Practical solutions. Clear processes. Business focus.", "Six principles that shape every engagement.") + f'''
<section class="sec"><div class="container"><div class="grid g3">{"".join(card(i, t, d) for i, t, d in WHY)}</div></div></section>{cta_band()}'''
page("why-noventra.html", "Why Choose Noventra: HR Consulting in Thane &amp; Mumbai",
     "Practical, process-led, scalable, people-focused, data-aware and business-minded HR consulting for businesses in Thane and Mumbai.", "", why)

# ======================= HR STORE (enquiry-based; architecture-ready) =======================
def mailto_request(pid, title):
    body = "Hello Noventra,\nI would like to know about the %s plan (Plan ID: %s).\n\nName:\nCompany:\nPhone:" % (title, pid)
    return f"mailto:{EMAIL}?subject={quote('Plan enquiry: ' + title + ' (' + pid + ')')}&body={quote(body)}"

def plan_href(pid): return f"product-{pid.lower()}.html"
def price_line(price, dl): return f'<p><span class="price">₹{price} a month</span><br>{dl} downloads a month</p>' if SHOW_PRICES else ""

def plan_card(p):
    pid, t, n, price, dl, short, _ = p
    return (f'<div class="card prod" data-product-id="{pid}"><span class="tag">{n} resources</span><h3>{t}</h3><p>{short}</p>{price_line(price, dl)}'
            f'<span class="price" data-price="" hidden></span>'
            f'<div class="btns tight"><a class="btn btn-outline btn-sm" href="{plan_href(pid)}">View details</a>'
            f'<a class="btn btn-primary btn-sm" href="{esc(mailto_request(pid, t))}">{ic("mail")} Enquire about this plan</a></div></div>')

def included(items):
    out = ""
    for cat in dict.fromkeys(r[2] for r in items):
        group = [r for r in items if r[2] == cat]
        named = "".join(f"<li>{esc(r[1])}</li>" for r in group if r[1])
        more = len(group) - sum(1 for r in group if r[1])
        extra = f"<p>Plus {more} more resources. Ask us for the current list.</p>" if more else ""
        label = "HR administration" if cat == "HR" else cat
        out += f'<details><summary><b>{esc(label)}</b> ({len(group)})</summary><ul>{named}</ul>{extra}</details>'
    return out

ENQUIRY_HOW = "Plans are enquiry-based for now. Choose a plan, send a request, and we reply with delivery details and the next step. Each plan includes everything in the plan before it."
STORE_HOW = "Choose a plan, pay securely through Razorpay and download your files. Plans without a Buy button are available on request."
store = phero("HR Store", "HR resource plans for every stage", "Five plans, from core HR documents to the full catalogue of 289 resources.") + f'''
<section class="sec"><div class="container"><div class="card hl" style="margin-bottom:26px"><h3>{ic("cart")}How the HR Store works</h3><p>{STORE_HOW if STORE_API else ENQUIRY_HOW}</p></div>
<div class="grid g3">{"".join(plan_card(p) for p in PLANS)}</div></div></section>{cta_band("Need something custom?", "We can adapt any format to your policies and workflow.")}'''
page("hr-store.html", "HR Resource Plans | HR Consultants in Thane",
     "Five HR resource plans from Noventra, HR consultants in Thane: core HR documents up to 289 formats for manufacturing, corporate, textile and jewellery teams.", "hr-store.html", store)

prev_n, prev_name = 0, ""
for pid, t, n, price, dl, short, desc in PLANS:
    items = CATALOGUE[:n]
    counts = "".join(f'<li>{ic("check")}{label}: {sum(r[3] == k for r in items)}</li>' for k, label in TYPE_NOTES if any(r[3] == k for r in items))
    builds = f"<p>Includes everything in {prev_name}, plus {n - prev_n} more resources.</p>" if prev_name else ""
    form = (form_open(f"req-{pid.lower()}", f"Plan enquiry: {t} ({pid})", AUTO, f"HR Store: {pid}", "Thank you. Your request has been received.",
                      "You will also receive a confirmation email. We will reply with details of this plan shortly.")
            + hidden(product_id=pid, product_title=t)
            + '<label>Your name<input name="name" required autocomplete="name"></label><label>Company<input name="company" autocomplete="organization"></label>'
              '<div class="row2"><label>Email address<input type="email" name="email" required autocomplete="email"></label><label>Phone / WhatsApp<input type="tel" name="phone" autocomplete="tel" inputmode="tel"></label></div>'
              '<label>Anything we should know?<textarea name="message" rows="3"></textarea></label>' + form_close("Send enquiry"))
    pbody = (phero(f'<a href="hr-store.html">HR Store</a> / {t}', t, short) +
        f'''<section class="sec" data-product-id="{pid}"><div class="container split" style="align-items:start"><div><span class="tag">{n} resources</span>
<h2 style="margin:12px 0">About this plan</h2><p>{desc}</p>{builds}{price_line(price, dl)}
<h3 style="margin-top:18px">How resources are delivered</h3><ul class="ticks" style="margin-top:10px">{counts}</ul>
<span class="price" data-price="" hidden></span>
<div class="btns"><a class="btn btn-primary" href="{esc(mailto_request(pid, t))}">{ic("mail")} Enquire about this plan</a><a class="btn btn-outline" href="hr-store.html">Compare plans</a></div></div>{form}</div></section>
<section class="sec alt"><div class="container"><article class="prose narrow"><h2>What is included</h2><p>Open a category to see its resources.</p>{included(items)}</article></div></section>''')
    page(plan_href(pid), f"{t} plan: {n} HR resources", f"{short} Enquire with Noventra, HR consultants in Thane.", "hr-store.html", pbody)
    prev_n, prev_name = n, t

# machine-readable catalogue for the future store (no file URLs, price hidden)
catalog = {"version": 2, "currency": "INR", "price_visible": SHOW_PRICES, "products": [
    {"id": pid, "slug": f"product-{pid.lower()}", "title": t, "category": "Plan", "description": desc, "resource_count": n,
     "price": price if SHOW_PRICES else None, "status": "enquiry", "delivery": {"mode": "enquiry", "file_ref": None}} for pid, t, n, price, dl, short, desc in PLANS]}
os.makedirs("data", exist_ok=True)
json.dump(catalog, open("data/products.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)

# ======================= FREE RESOURCES =======================
def res_card(r):
    rid, t, what, fmt, acc = r
    auto = (f"Thank you for requesting the {t}. We will email it to you shortly. If you do not see it, please check your spam folder or WhatsApp us on https://wa.me/917400219180")
    if acc == "form":
        get = (f'<details class="getbox"><summary class="btn btn-outline btn-sm">{ic("download")} Get this resource</summary>'
               + form_open(f"get-{rid.lower()}", f"Free resource request: {html.unescape(t)} ({rid})", auto, f"Free Resources: {rid}", "Thank you. Your request has been received.",
                           f"We will email the {html.unescape(t)} to the address you gave. If it does not arrive within a few minutes, check your spam folder.")
               + hidden(resource_id=rid, resource_title=html.unescape(t))
               + '<label>Name<input name="name" required autocomplete="name"></label><label>Email<input type="email" name="email" required autocomplete="email"></label>'
                 '<label>Company<input name="company" required autocomplete="organization"></label>' + form_close("Email me this resource") + '</details>')
        how = "Short form (name, email, company), then emailed to you"
    else:
        get = f'<a class="btn btn-primary btn-sm" href="{acc}" download>{ic("download")} Download</a>'; how = "Direct download, no form"
    return (f'<div class="card res" data-resource-id="{rid}"><span class="tag">Free</span><h3>{ic("clipboard")}{t}</h3><p>{what}</p>'
            f'<dl class="rmeta"><div><dt>Format</dt><dd>{fmt}</dd></div><div><dt>How to get it</dt><dd>{how}</dd></div></dl>{get}</div>')

free = phero("Free Resources", "Practical HR tools for everyday work", "Free checklists, forms and trackers from the Noventra library.") + f'''
<section class="sec"><div class="container"><div class="grid g3 how3"><div class="step"><h3>Choose</h3><p>Pick the resource you need. Each card shows what it is and its file format.</p></div>
<div class="step"><h3>Share your details</h3><p>Fill a short form with your name, email and company. It takes under a minute.</p></div>
<div class="step"><h3>Get it by email</h3><p>You will see a confirmation on screen, and the resource is sent to your email. Check your spam folder if you do not see it.</p></div></div>
<div class="grid g2" style="margin-top:28px">{"".join(res_card(r) for r in RESOURCES)}</div></div></section>{cta_band()}'''
page("free-resources.html", "Free HR Checklists &amp; Templates for Indian Businesses",
     "Free HR checklists, forms and trackers: daily HR checklist, payroll pre-processing, interview evaluation and more. Get each by email from Noventra, Thane.", "", free)

# ======================= KNOWLEDGE CENTRE =======================
def art_card(a): return card(KNOW_ICON[a["cat"]], a["title"], a["desc"], a["file"], "Read article", extra=f'<span class="tag">{a["cat"]}</span>')
kc_secs = "".join(f'<h2 class="cat-h" id="{slug(c)}">{c}</h2><div class="grid g3">' + "".join(art_card(a) for a in ARTICLES if a["cat"] == c) + "</div>" for c in KNOW_CATS)
kc = phero("Knowledge Centre", "HR knowledge for better decisions", "Practical articles on HR operations, payroll and compliance, and recruitment.") + f'''
<section class="sec"><div class="container"><p class="cat-nav">{"".join(f'<a href="#{slug(c)}">{c}</a>' for c in KNOW_CATS)}</p>{kc_secs}</div></section>{cta_band("Want a topic covered?", "Tell us which HR question you would like answered next.")}'''
page("knowledge-centre.html", "HR Knowledge Centre: Operations, Payroll &amp; Compliance, Recruitment",
     "Practical HR articles on HR operations, payroll and compliance, and recruitment from Noventra Corporate Services, HR consultants in Thane and Mumbai.", "knowledge-centre.html", kc)

for a in ARTICLES:
    others = [x for x in ARTICLES if x is not a and x["cat"] == a["cat"]] or [x for x in ARTICLES if x is not a][:2]
    ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": html.unescape(a["title"]), "description": html.unescape(a["desc"]),
                     "articleSection": html.unescape(a["cat"]), "datePublished": BUILD_DATE, "dateModified": BUILD_DATE,
                     "author": {"@type": "Organization", "name": "Noventra Corporate Services"}, "mainEntityOfPage": SITE + a["file"]}, ensure_ascii=False)
    body = (phero(f'<a href="knowledge-centre.html">Knowledge Centre</a> / {a["cat"]}', a["title"], a["desc"]) +
        f'''<section class="sec"><div class="container art"><article class="prose"><p class="art-meta"><span class="tag">{a["cat"]}</span> <span>Noventra Corporate Services · {datetime.date.fromisoformat(BUILD_DATE).strftime("%d %B %Y").lstrip("0")}</span></p>{a["body"].replace(NOTE, "")}
<p class="note"><b>Note:</b> This article is general guidance for business and HR teams. Statutory rates, due dates and rules change, so confirm against current government notifications or with your professional adviser before acting.</p>
<div class="btns"><a class="btn btn-outline" href="knowledge-centre.html">{ic("arrow")} Back to Knowledge Centre</a></div></article>
<aside><h3>Related articles</h3>{"".join(f'<a class="rel" href="{x["file"]}"><span class="tag">{x["cat"]}</span><b>{x["title"]}</b></a>' for x in others[:2])}
<div class="card hl" style="margin-top:18px"><h3>{ic("calendar")}Need help with this?</h3><p>Talk to us about your HR requirement.</p><a class="btn btn-primary btn-sm" style="align-self:flex-start" href="{CTA_HREF}">{CTA_TEXT}</a></div></aside></div></section>''')
    page(a["file"], a["title"], a["desc"], "knowledge-centre.html", body, jsonld=f'<script type="application/ld+json">{ld}</script>', og_type="article")

# ======================= CAREERS =======================
car = phero("Careers", "Work with Noventra", "For career and associate enquiries, contact us.") + f'''
<section class="sec"><div class="container split"><div>{eyebrow("Join us")}<h2>Career and associate enquiries</h2><p style="margin:12px 0">Send your CV and a short note on the work you do. We will get back to you when there is a suitable fit.</p>
<div class="btns"><a class="btn btn-primary" href="mailto:{EMAIL}?subject=CV%20%2F%20Enquiry">{ic("mail")} Send CV / Enquiry</a>{wa("Hi Noventra, I would like to make a career enquiry.")}</div></div>{fig("brand-team.svg", "Noventra team and associate network")}</div></section>'''
page("careers.html", "Careers: HR Consulting Jobs in Thane &amp; Mumbai", "Career and associate enquiries at Noventra Corporate Services, HR consultants in Thane and Mumbai.", "", car)

# ======================= CONTACT =======================
con = phero("Contact Us", "Let’s discuss your requirement.", "Enquiries on HR consulting, recruitment, payroll, documentation, compliance, MIS dashboards, training and business consulting.") + f'''
<section class="sec"><div class="container split" style="align-items:start"><div>
<h2 style="margin-bottom:14px">Business Enquiries</h2>
{"".join(f'<div class="info">{ic("phone")}<div><b>Mobile</b><a href="tel:{n}">+91 {d}</a></div></div>' for n, d in PHONES)}
<div class="info">{ic("mail")}<div><b>Email</b><a href="mailto:{EMAIL}">{EMAIL}</a><br><a href="mailto:{EMAIL2}">{EMAIL2}</a></div></div>
<div class="info">{ic("whatsapp")}<div><b>WhatsApp</b><a href="{esc(wa_url())}" target="_blank" rel="noopener">Start a chat on +91 {PHONES[0][1]}</a></div></div>
<div class="info">{ic("pin")}<div><b>Location</b>{(ADDRESS_FULL + "<br>") if ADDRESS_FULL else ""}{LOCATION}</div></div></div>
<div id="discovery-call"><h2 style="margin-bottom:14px">{CTA_TEXT}</h2>{enquiry_form("contact-enquiry", "Contact page")}</div></div></section>'''
page("contact.html", "Contact HR Consultants in Thane &amp; Mumbai | Free HR Discovery Call",
     "Contact Noventra Corporate Services in Thane: call, WhatsApp or email, or book a free 20-minute HR discovery call.", "contact.html", con)

# ======================= LEGAL, 404, SITEMAP =======================
UPD = "9 December 2026"
privacy = phero("Privacy Policy", "Privacy Policy", f"How Noventra Corporate Services collects, uses and protects your information. Last updated: {UPD}.") + f'''
<section class="sec"><div class="container"><article class="prose narrow">
<h2>Who we are</h2><p>Noventra Corporate Services ("Noventra", "we") provides HR and business consulting from {LOCATION}, India. This policy explains how we handle personal information collected through this website. Contact: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<h2>Information we collect</h2><ul><li><b>Information you give us:</b> name, company, company size, phone number, email address and the details of your requirement, when you submit an enquiry, request a template or free resource, or contact us by email or WhatsApp.</li>
<li><b>Technical information:</b> if analytics is enabled, standard information such as pages viewed, device and browser type and approximate location, collected through cookies or similar technologies.</li></ul>
<h2>How we use it</h2><ul><li>To respond to your enquiry and schedule discovery calls.</li><li>To send the resource or template you requested.</li><li>To send a confirmation of your submission.</li><li>To understand how the website is used and improve it.</li><li>To meet legal and accounting obligations.</li></ul>
<p>We do not sell your personal information.</p>
<h2>Who we share it with</h2><p>We share information only with service providers who help us run the website and handle your requests, such as our payment gateway (Razorpay), hosting, form-delivery and email providers and our analytics provider, and where required by law. These providers process information on our behalf and may store it on servers outside India.</p>
<h2>Cookies and analytics</h2><p>We may use Google Analytics to understand website use. You can block or delete cookies in your browser settings, or use Google's opt-out tools.</p>
<h2>How long we keep it</h2><p>We keep enquiry information for as long as needed to deal with your request and our business relationship, and for any period required by law, after which we delete or anonymise it.</p>
<h2>Security</h2><p>We take reasonable steps to protect information, but no method of transmission over the internet is completely secure.</p>
<h2>Your rights</h2><p>Subject to applicable Indian law, including the Digital Personal Data Protection Act, 2023, you may ask us to access, correct or delete your personal information, or withdraw consent for its use. Email <a href="mailto:{EMAIL}">{EMAIL}</a> and we will respond.</p>
<h2>Third-party links</h2><p>This website links to services such as WhatsApp. Their own privacy policies apply when you use them.</p>
<h2>Changes</h2><p>We may update this policy and will change the date above when we do.</p>
</article></div></section>'''
page("privacy-policy.html", "Privacy Policy", "Privacy Policy of Noventra Corporate Services, HR consultants in Thane: what we collect, how we use it and your rights.", "", privacy)

ENQUIRY_TERMS = "<h2>HR Store enquiries</h2><p>The HR Store is enquiry-based. A request is not an order, and pricing, availability and delivery terms are confirmed by us in writing.</p>"
STORE_TERMS = '<h2>HR Store purchases</h2><p>Prices are in Indian rupees. Payments are processed by Razorpay. After payment is confirmed you receive a time-limited download link. A purchase licenses the files for your own organisation; you may not resell or redistribute them. See our <a href="refund-policy.html">Refund Policy</a>.</p>'
terms = phero("Terms &amp; Conditions", "Terms &amp; Conditions", f"The terms that apply when you use this website. Last updated: {UPD}.") + f'''
<section class="sec"><div class="container"><article class="prose narrow">
<h2>Using this website</h2><p>By using this website you agree to these terms. If you do not agree, please do not use it.</p>
<h2>Information and advice</h2><p>Content on this website, including articles, checklists and templates, is general information for businesses. It is not legal, tax or financial advice. Laws, rates and due dates change, so please confirm what applies to you with a qualified adviser. Consulting services are provided only under a written agreement or work order with Noventra.</p>
<h2>Free resources and templates</h2><p>Free resources and templates are provided as is, for your own internal business use. You may adapt them for your organisation, but you may not resell, redistribute or publish them as your own without our written permission. Templates must be reviewed against your policies and applicable law before use.</p>
{STORE_TERMS if STORE_API else ENQUIRY_TERMS}
<h2>Intellectual property</h2><p>The content, design, logo and materials on this website belong to Noventra Corporate Services or its licensors and are protected by law.</p>
<h2>Your submissions</h2><p>Information you submit through forms must be accurate and must not be unlawful or infringe anyone's rights. How we handle it is explained in our <a href="privacy-policy.html">Privacy Policy</a>.</p>
<h2>Limitation of liability</h2><p>To the extent permitted by law, Noventra is not liable for any loss arising from your use of this website or reliance on its content. We do not guarantee that the website will be uninterrupted or error-free.</p>
<h2>Third-party links</h2><p>We are not responsible for the content or practices of third-party websites or services linked from this site.</p>
<h2>Governing law</h2><p>These terms are governed by the laws of India. Courts at Thane, Maharashtra will have jurisdiction, subject to applicable law.</p>
<h2>Contact</h2><p>Questions about these terms: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</article></div></section>'''
page("terms.html", "Terms &amp; Conditions", "Terms and conditions for using the Noventra Corporate Services website, free resources and HR Store enquiries.", "", terms)

if STORE_API:
    refund = phero("Refund Policy", "Refund &amp; Delivery Policy", "How HR Store purchases are delivered and refunded.") + f'''
<section class="sec"><div class="container"><article class="prose narrow">
<h2>Delivery</h2><p>Plans are digital downloads. A download link appears as soon as payment is confirmed and stays valid for 7 days. No physical goods are shipped.</p>
<h2>Refunds</h2><p>Because files are delivered instantly, sales are final except where you were charged twice, or the files are missing, damaged or materially different from the description and we cannot fix this.</p>
<h2>How to ask</h2><p>Email <a href="mailto:{EMAIL}">{EMAIL}</a> with your order ID within 7 days of purchase. Approved refunds go back to the original payment method, usually within 5 to 7 working days.</p>
</article></div></section>'''
    page("refund-policy.html", "Refund &amp; Delivery Policy", "Delivery and refund terms for Noventra HR Store purchases.", "", refund)

nf = phero("Page not found", "We couldn’t find that page", "The link may be old or mistyped.") + f'<section class="sec"><div class="container"><div class="btns" style="margin:0"><a class="btn btn-primary" href="index.html">Go to homepage</a><a class="btn btn-outline" href="contact.html">Contact us</a></div></div></section>'
page("404.html", "Page not found", "Page not found.", "", nf, noindex=True)

# sitemap + robots
urls = "".join(f"<url><loc>{SITE if f == 'index.html' else SITE + f}</loc><lastmod>{BUILD_DATE}</lastmod><priority>{'1.0' if f == 'index.html' else '0.7'}</priority></url>" for f in PAGES)
open("sitemap.xml", "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
open("robots.txt", "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")
write_assets()
print("built", len(PAGES), "pages")
