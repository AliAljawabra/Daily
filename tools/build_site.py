#!/usr/bin/env python3
"""Builds the alitutors.com static site into docs/.

    python3 tools/build_site.py

Every page shares one header, footer and stylesheet (docs/assets/site.css), so
change the nav, footer, rates or contact details HERE and re-run, rather than
editing the generated docs/*.html files by hand (they are overwritten).

Facts that live in one place:
  * RATES / links / contact details: the constants just below.
  * Subject pages: the SUBJECTS list.
  * Analytics: set UMAMI_WEBSITE_ID (blank = off). Clicks on the intro-call,
    WhatsApp, phone, email and Stripe links are then counted automatically,
    and the privacy policy updates itself to say so.
"""
import html
import json
import re
import subprocess
from datetime import date
from urllib.parse import quote
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
SITE = "https://alitutors.com"

CALL = "https://calendar.app.google/m9L2FUsJ7jZ5LGun6"
STRIPE_A = "https://buy.stripe.com/6oU00j6Oq3tb0mP0uFgMw01"   # A-level block of five
STRIPE_G = "https://buy.stripe.com/8x2aEX0q28Nv5H95OZgMw02"   # GCSE, KS3 and 11+ block of five
PHONE_TEL = "+447397270583"
PHONE = "07397 270583"
EMAIL = "alitutoring@outlook.com"
# Fill these in later and re-run the build. Blank = not emitted.
SAME_AS = []              # public profile URLs (Google Business Profile, directory listings, ...)
GSC_VERIFICATION = ""     # content="" of Google Search Console's google-site-verification meta tag
BING_VERIFICATION = ""    # content="" of Bing Webmaster Tools' msvalidate.01 meta tag
UMAMI_WEBSITE_ID = ""     # Umami Cloud "Website ID". Blank = no analytics script at all.
WA_NUMBER = "447397270583"   # WhatsApp wants the international format, no "+"

TIERS = {
    "A": dict(label="A-level", rate=35, block=175, stripe=STRIPE_A),
    "G": dict(label="GCSE, KS3 & 11+", rate=32, block=160, stripe=STRIPE_G),
}

esc = html.escape
TODAY = date.today().isoformat()
YEAR = date.today().year

# --------------------------------------------------------------------------
# Subjects
# --------------------------------------------------------------------------
HONEST_RECENT = ("I sat these papers recently, so the specifications and mark schemes "
                 "I teach from are the current ones.")

SUBJECTS = [
    dict(
        slug="a-level-maths", name="A-level Maths", level="A-level", tier="A",
        title="A-level Maths Tutor, Online from Bath",
        desc="One-to-one A-level Maths tutoring online for AQA, Edexcel and OCR. Pure, Statistics and Mechanics, tailored to your target grade. £35/hour, from Bath.",
        h1="A-level Maths tutoring",
        lede="Pure, Statistics and Mechanics, taught to your exam board's specification and your target grade. I sat A-level Maths recently and got an A, so the papers are still fresh in my mind.",
        card="Pure, Statistics and Mechanics for AQA, Edexcel and OCR.",
        boards="AQA, Edexcel, OCR",
        topics=[
            ("Pure Mathematics", ["Algebra and functions", "Coordinate geometry", "Sequences and series", "Trigonometry", "Exponentials and logarithms", "Differentiation and integration", "Proof, vectors and numerical methods"]),
            ("Statistics", ["Sampling and data presentation, including the large data set", "Probability", "Binomial and normal distributions", "Hypothesis testing"]),
            ("Mechanics", ["Kinematics, including variable acceleration", "Forces and Newton's laws", "Moments", "Projectiles"]),
        ],
        structure_h="How the exams work",
        structure=[
            "A-level Maths is examined in three 2-hour papers, each worth 100 marks. How Pure, Statistics and Mechanics are split between the papers depends on the exam board, so we work from your board's specification and past papers.",
        ],
        lose=[
            "Algebraic slips in long, multi-step questions",
            "Not showing enough working in &ldquo;show that&rdquo; and proof questions",
            "Mechanics modelling: naming the assumptions the question is looking for",
            "Hypothesis test conclusions that aren't written in context",
        ],
        results=[("A", "A-level Maths"), ("A*A*A", "All three A-levels")],
        review=None,
        faq=[
            ("Which exam boards do you teach?",
             "<p>AQA, Edexcel and OCR. Lessons are tailored to the board your school sits, so the question styles match your papers.</p>"),
            ("Can lessons focus on the topics I find hardest?",
             "<p>That's what the free intro call is for: we talk through what's needed (topics, exam board and target grade) and plan from there.</p>"),
            ("Do you teach Year 12 and Year 13?",
             "<p>Yes, both years of the A-level, tailored to what the student is covering in school.</p>"),
        ],
    ),
    dict(
        slug="a-level-economics", name="A-level Economics", level="A-level", tier="A",
        title="A-level Economics Tutor, Online from Bath",
        desc="One-to-one A-level Economics tutoring online, tailored to your exam board. A* in Economics, 96% in Edexcel A Paper 3. £35/hour, from Bath.",
        h1="A-level Economics tutoring",
        lede="Micro, macro and the synoptic paper, taught to your exam board and target grade. I took Edexcel A myself and got an A*, including 96% in Paper 3.",
        card="Micro, macro and the synoptic paper, for Edexcel, AQA and OCR.",
        boards="Edexcel A, AQA, OCR",
        topics=[
            ("Theme 1: Markets and market failure", ["How markets work: supply, demand and elasticity", "Market failure", "Government intervention"]),
            ("Theme 2: The UK economy", ["Measures of economic performance", "Aggregate demand and aggregate supply", "Economic growth", "Macroeconomic objectives and policies"]),
            ("Theme 3: Business behaviour and the labour market", ["Business growth and objectives", "Revenues, costs and profits", "Market structures", "The labour market"]),
            ("Theme 4: A global perspective", ["International economics", "Poverty and inequality", "Emerging and developing economies", "The financial sector and the role of the state"]),
        ],
        topics_note="Themes shown are for Edexcel A, the specification I sat. AQA and OCR group the same ideas differently, so we follow your board's structure.",
        structure_h="How the exams work",
        structure=[
            "Edexcel A has three papers. <b>Paper 1</b> is Markets and business behaviour (Themes 1 and 3), <b>Paper 2</b> is The national and global economy (Themes 2 and 4), and <b>Paper 3</b> is Microeconomics and macroeconomics: the synoptic paper, drawing on all four themes.",
            "Across all of them, marks go to diagrams that are explained, chains of reasoning, quantitative skills and evaluation.",
        ],
        lose=[
            "Describing a point without developing it into a chain of reasoning",
            "Evaluation that could apply to any case, rather than the context given",
            "Diagrams that are drawn but not explained",
            "Data-response answers that don't use the extract",
        ],
        results=[("A*", "A-level Economics"), ("96%", "Paper 3, Edexcel A")],
        review=None,
        faq=[
            ("I'm on AQA or OCR, not Edexcel. Can you still help?",
             "<p>Yes. Lessons are tailored to whichever board your school sits. Edexcel A is the specification I sat myself.</p>"),
            ("What is Paper 3?",
             "<p>On Edexcel A, Paper 3 is the synoptic paper, bringing together micro and macro across all four themes.</p>"),
            ("Do I need to be good at maths for Economics?",
             "<p>Some. Quantitative skills such as elasticity, the multiplier and real versus nominal figures are assessed across the papers, so we practise them as they come up.</p>"),
        ],
    ),
    dict(
        slug="a-level-philosophy", name="A-level Philosophy", level="A-level", tier="A",
        title="A-level Philosophy Tutor, Online from Bath",
        desc="One-to-one A-level Philosophy tutoring online for AQA. A* with 196/200 across both papers. Epistemology, ethics and metaphysics. £35/hour, from Bath.",
        h1="A-level Philosophy tutoring",
        lede="Epistemology, moral philosophy, and the metaphysics of God and of mind. I took AQA Philosophy myself and got an A*, with 196/200 across the two papers.",
        card="Epistemology, ethics and metaphysics, for AQA.",
        boards="AQA",
        topics=[
            ("Paper 1: Epistemology", ["What knowledge is", "Perception", "Reason as a source of knowledge", "The limits of knowledge and scepticism"]),
            ("Paper 1: Moral philosophy", ["Utilitarianism", "Kantian ethics", "Aristotelian virtue ethics", "Applied ethics", "Meta-ethics"]),
            ("Paper 2: Metaphysics of God", ["Arguments for the existence of God", "The attributes of God", "The problem of evil", "Religious language"]),
            ("Paper 2: Metaphysics of mind", ["Dualism", "Physicalism", "Functionalism", "The problem of other minds"]),
        ],
        structure_h="How the exams work",
        structure=[
            "AQA A-level Philosophy is examined in two papers, each 3 hours and worth 100 marks. Paper 1 covers Epistemology and Moral philosophy; Paper 2 covers the Metaphysics of God and the Metaphysics of mind.",
            "With that much writing time, a big part of doing well is building a clear argument and weighing it up, rather than listing everything you know.",
        ],
        lose=[
            "Listing arguments instead of evaluating them",
            "Skipping the strongest objections and the replies to them",
            "Lopsided answers: all knowledge, very little judgement",
            "Running short of time across a three-hour paper",
        ],
        results=[("A*", "A-level Philosophy"), ("196/200", "Both AQA papers, combined")],
        review=None,
        faq=[
            ("Which specification do you teach?",
             "<p>AQA A-level Philosophy, the specification I sat myself.</p>"),
            ("What makes a strong Philosophy essay?",
             "<p>Broadly: a clear line of argument, precise use of the arguments and key terms, real engagement with objections, and a reasoned judgement at the end.</p>"),
            ("Do I need to have studied Philosophy before?",
             "<p>No. If you're at A-level, we start from what you've covered in school and build from there.</p>"),
        ],
    ),
    dict(
        slug="gcse-maths", name="GCSE Maths", level="GCSE", tier="G",
        title="GCSE Maths Tutor, Online from Bath",
        desc="One-to-one GCSE Maths tutoring online, Foundation and Higher, for AQA, Edexcel and OCR. Tailored to your target grade. £32/hour, from Bath.",
        h1="GCSE Maths tutoring",
        lede="Foundation and Higher tier, taught to your exam board and target grade, from number and algebra to geometry and statistics. I sat my GCSEs recently, with 8s and 9s in 10 subjects, so the current papers are familiar to me.",
        card="Foundation and Higher tier: number, algebra, geometry and statistics.",
        boards="AQA, Edexcel, OCR",
        topics=[
            ("Number and algebra", ["Fractions, percentages and standard form", "Expressions, equations and formulae", "Graphs and sequences", "Quadratics and simultaneous equations"]),
            ("Ratio, proportion and geometry", ["Ratio and proportion", "Compound measures and rates of change", "Angles, area and volume", "Trigonometry and Pythagoras", "Transformations and vectors (Higher)"]),
            ("Probability and statistics", ["Probability, including tree diagrams", "Averages and spread", "Charts and graphs", "Sampling and cumulative frequency (Higher)"]),
        ],
        structure_h="How the exams work",
        structure=[
            "GCSE Maths is examined in three papers, including a non-calculator paper, at one of two tiers: <b>Foundation</b> (grades 1 to 5) or <b>Higher</b> (grades 4 to 9). Your school decides the tier, and lessons follow it.",
        ],
        lose=[
            "Not showing working, so method marks are lost even when the answer is wrong",
            "Algebra: rearranging formulae and expanding brackets",
            "Ratio and proportion problems set in context",
            "Unfamiliar multi-step problems where the first step isn't obvious",
        ],
        results=[("8s &amp; 9s", "GCSEs (10 subjects)")],
        review="claire",
        faq=[
            ("Foundation or Higher tier?",
             "<p>Your school decides which tier a student is entered for. Lessons follow whichever it is. If you're unsure, mention it when you get in touch.</p>"),
            ("Which exam boards do you teach?",
             "<p>AQA, Edexcel and OCR, among others. Lessons are tailored to the board your school sits.</p>"),
            ("My child is in Year 7 to 9. Can you help?",
             "<p>Yes, see <a href=\"ks3-maths-science.html\">KS3 Maths &amp; Science</a>, at the same rates as GCSE.</p>"),
        ],
    ),
    dict(
        slug="gcse-science", name="GCSE Combined & Triple Science", level="GCSE", tier="G",
        title="GCSE Science Tutor, Combined & Triple",
        desc="One-to-one GCSE Combined and Triple Science tutoring online: Biology, Chemistry and Physics for AQA, Edexcel and OCR. £32/hour, from Bath.",
        h1="GCSE Combined &amp; Triple Science tutoring",
        lede="Biology, Chemistry and Physics, taught to your exam board, whether you're sitting Combined or Triple Science. I sat my GCSEs recently, with 8s and 9s in 10 subjects, so the current specifications are familiar to me.",
        card="Combined and Triple: Biology, Chemistry and Physics.",
        boards="AQA, Edexcel, OCR",
        topics=[
            ("Biology", ["Cell biology and organisation", "Infection and response", "Bioenergetics: photosynthesis and respiration", "Homeostasis and inheritance", "Evolution and ecology"]),
            ("Chemistry", ["Atomic structure and the periodic table", "Bonding and structure", "Quantitative chemistry", "Chemical and energy changes", "Rates of reaction and organic chemistry", "Chemical analysis, the atmosphere and resources"]),
            ("Physics", ["Energy", "Electricity", "Particle model of matter", "Atomic structure and radiation", "Forces and motion", "Waves and magnetism"]),
        ],
        structure_h="Combined or Triple?",
        structure=[
            "<b>Combined Science</b> is worth two GCSEs and covers a core of Biology, Chemistry and Physics. <b>Triple Science</b> (separate Biology, Chemistry and Physics) is three GCSEs with more content. Combined is typically examined in six papers; Triple in two per science. Your school decides which one a student sits, and I teach both.",
        ],
        lose=[
            "Rearranging equations and keeping track of units in Physics calculations",
            "Extended-response questions with no clear structure",
            "Required practicals: method, variables and evaluating results",
            "Imprecise use of key terms, such as &ldquo;energy&rdquo; versus &ldquo;force&rdquo;",
        ],
        results=[("8s &amp; 9s", "GCSEs (10 subjects)")],
        review="claire",
        faq=[
            ("Combined or Triple Science?",
             "<p>Your school enters each student for one or the other. Combined Science is two GCSEs; Triple Science is three separate GCSEs. Lessons follow whichever your child is sitting.</p>"),
            ("Are the required practicals part of the exam?",
             "<p>Yes. Questions on the required practicals appear in the written papers, so method, variables and evaluation are all worth practising.</p>"),
            ("Which exam boards do you teach?",
             "<p>AQA, Edexcel and OCR, among others. Lessons are tailored to the board your school sits.</p>"),
        ],
    ),
    dict(
        slug="gcse-business-studies", name="GCSE Business Studies", level="GCSE", tier="G",
        title="GCSE Business Studies Tutor, Online from Bath",
        desc="One-to-one GCSE Business Studies tutoring online. Marketing, finance, operations and exam technique. £32/hour, from Bath.",
        h1="GCSE Business Studies tutoring",
        lede="Marketing, finance, operations and the exam technique that helps turn knowledge into marks. One student I tutored went from a grade 3 to a grade 8.",
        card="Marketing, finance, operations and exam technique.",
        boards="AQA, Edexcel, OCR",
        topics=[
            ("Business in the real world", ["Enterprise and entrepreneurs", "Business ownership and aims", "Stakeholders", "Technology, ethics and the economic climate"]),
            ("Operations and people", ["Production and quality", "Suppliers and customer service", "Organisational structures", "Recruitment, motivation and training"]),
            ("Marketing and finance", ["Market research and segmentation", "The marketing mix", "Sources of finance", "Cash flow, break-even and profit"]),
        ],
        structure_h="How the exams work",
        structure=[
            "GCSE Business Studies is examined in two written papers, mixing short answers, calculations and longer questions set around a business case study. The longer questions reward applying your knowledge to the business in front of you and reaching a justified conclusion.",
        ],
        lose=[
            "Describing a concept instead of applying it to the business in the question",
            "Extended answers that never reach a justified recommendation",
            "Finance calculations: break-even, margins and cash flow",
            "Imprecise definitions of key terms",
        ],
        results=[("8s &amp; 9s", "GCSEs (10 subjects)")],
        review="sarah",
        faq=[
            ("Which exam boards do you teach?",
             "<p>AQA, Edexcel and OCR, among others. Lessons are tailored to the board your school sits.</p>"),
            ("Is there much maths in Business Studies?",
             "<p>A little. Finance questions use break-even, profit margins and cash flow, usually in a business case-study setting.</p>"),
            ("My child has written Business Studies off. Is it too late?",
             "<p>Every student is different, but one parent wrote that their daughter was on a grade 3 and finished on a grade 8. Get in touch and we can talk through where your child is now.</p>"),
        ],
    ),
    dict(
        slug="ks3-maths-science", name="KS3 Maths & Science", level="KS3", tier="G", suffix=" (Years 7 to 9)",
        title="KS3 Maths & Science Tutor, Years 7-9",
        desc="One-to-one KS3 Maths and Science tutoring online for Years 7 to 9, tailored to what's covered in school. £32/hour, from Bath.",
        h1="KS3 Maths &amp; Science tutoring",
        lede="Years 7 to 9 Maths and Science, tailored to what the student is covering in school. A confident start can make the step up to GCSE feel smaller.",
        card="Years 7 to 9 Maths and Science, tailored to what's covered in school.",
        boards="School curriculum",
        boards_label="Follows",
        topics=[
            ("Maths", ["Number, fractions and percentages", "Algebra and equations", "Ratio and proportion", "Geometry and measures", "Probability and statistics"]),
            ("Science", ["Biology: cells, body systems and ecosystems", "Chemistry: particles, reactions and the periodic table", "Physics: forces, energy, electricity and waves"]),
        ],
        structure_h="Why start at KS3",
        structure=[
            "In many schools, GCSE content starts to appear in Year 9. Solid foundations in Years 7 and 8, especially in algebra, fractions and ratio, can make GCSE Maths and Science less of a jump.",
        ],
        lose=[
            "Fractions, decimals and percentages that were never quite secure",
            "Algebra introduced before the number work underneath it is solid",
            "Science vocabulary that gets muddled as topics pile up",
        ],
        lose_h="Where gaps often start",
        topics_intro="Lessons follow what the student is covering in school. These are the main areas.",
        structure_kicker="Why KS3", lose_kicker="Common gaps",
        results_h="Building towards GCSE",
        results_p="I sat my GCSEs recently, so I have a clear picture of what KS3 work leads into.",
        results=[("8s &amp; 9s", "GCSEs (10 subjects)")],
        review=None,
        faq=[
            ("Which years does KS3 cover?",
             "<p>Years 7 to 9, so students aged roughly 11 to 14. For younger students sitting entrance exams, see <a href=\"11-plus-maths.html\">11+ and 13+ entrance Maths</a>.</p>"),
            ("Is it the same price as GCSE?",
             "<p>Yes: &pound;32 per hour, or &pound;160 for a block of five lessons.</p>"),
            ("Do you follow the school curriculum?",
             "<p>Lessons are tailored to what the student is covering in school.</p>"),
        ],
    ),
    dict(
        slug="11-plus-maths", name="11+ & 13+ Entrance Maths", level="Entrance", tier="G",
        level_label="Years 5 and 6 (11+), and 13+ entry", kicker="Entrance exams",
        title="11+ & 13+ Maths Tutor, Online from Bath",
        desc="One-to-one Maths tutoring online for 11+ and 13+ entrance exams: private school papers, the ISEB Pre-Test and grammar school 11+. Years 5 and 6, £32/hour.",
        h1="11+ &amp; 13+ entrance exam Maths tutoring",
        lede="One-to-one Maths preparation for private school 11+ papers, the ISEB Pre&#8209;Test, grammar school 11+ and 13+ entrance. We work on secure core arithmetic first, then on the problem solving and speed these papers need.",
        card="Maths for private school 11+, the ISEB Pre&#8209;Test, grammar school 11+ and 13+ entrance. Years 5 and 6.",
        boards="Private &amp; grammar 11+, 13+, ISEB&nbsp;Pre&#8209;Test",
        boards_label="Exams",
        topics=[
            ("Number and arithmetic", ["Place value, rounding and negative numbers", "Written and mental methods for all four operations", "Fractions, decimals and percentages", "Factors, multiples, primes, squares and cubes"]),
            ("Problem solving and algebra", ["Multi-step word problems", "Ratio and proportion", "Sequences, simple equations and formulae", "Reasoning and logic questions"]),
            ("Geometry, measures and data", ["Area, perimeter and volume", "Angles, shapes and coordinates", "Units, time and money", "Tables, charts and averages"]),
        ],
        topics_intro="Lessons follow the exams your child is sitting and the dates they're sitting them. These are the main areas of entrance exam Maths.",
        structure_kicker="The exams", structure_h="How entrance exams work",
        structure=[
            "Formats vary from school to school. Many independent schools set their own papers, some use the <b>ISEB Common Pre&#8209;Test</b> (taken online, and it adapts to the student's answers), and grammar school 11+ tests are set by providers such as GL Assessment. <b>13+ entrance</b> has its own papers, sat later.",
            "Most entrance tests include English and reasoning as well as Maths. My lessons cover the Maths, planned around the dates and formats of the schools you're applying to.",
        ],
        lose=[
            "Rushing, and arithmetic slips under time pressure",
            "Word problems where the maths is hidden in the wording",
            "Topics a little beyond what's been covered in school so far",
            "Not checking answers, or spending too long on one question",
        ],
        results=[("8s &amp; 9s", "GCSEs (10 subjects)"), ("A*A*A", "A-levels")],
        results_h="My own results",
        results_p="Lessons are one-to-one and paced to your child, planned around the exams they're sitting.",
        review=None,
        faq=[
            ("Do you cover English and reasoning too?",
             "<p>No, I teach the Maths. Most entrance tests also include English and verbal or non-verbal reasoning, so plan for those separately.</p>"),
            ("When should we start?",
             "<p>Many families start in Year 5, a year before the 11+. I take students in Years 5 and 6, and for 13+ entrance.</p>"),
            ("Which exams do you prepare for?",
             "<p>Private school 11+ papers, the ISEB Common Pre&#8209;Test, grammar school 11+ tests and 13+ entrance. Tell me which schools you're applying to when you get in touch and we'll plan around their exams.</p>"),
            ("Is it the same price as GCSE?",
             "<p>Yes: &pound;32 per hour, or &pound;160 for a block of five lessons.</p>"),
        ],
    ),
]
BY_SLUG = {s["slug"]: s for s in SUBJECTS}

REVIEWS = {
    "sarah": dict(
        quote="My daughter was sitting at a grade 3 in Business Studies when we came to Ali. She finished with a grade 8 and she is absolutely over the moon, and honestly so are we. Ali took a subject she had written herself off in and gave her the confidence to actually enjoy it. We can't recommend him highly enough.",
        who="Sarah, parent", ctx="GCSE Business Studies, grade 3 to 8", hl="She finished with a grade 8"),
    "claire": dict(
        quote="Ali tutored my son in Maths and Chemistry during Year 11 and was a huge help. He was very organised, kind and supportive, and really helped my son to get to grips with what he was finding difficult. We were delighted with the exam results and I would highly recommend him.",
        who="Claire, parent", ctx="GCSE Maths &amp; Chemistry, Year 11", hl="We were delighted with the exam results"),
}


def wa_url(text="Hi Ali, I'd like to ask about tutoring."):
    return f"https://wa.me/{WA_NUMBER}?text={quote(text)}"


def photo(sizes, extra=""):
    return ('<img src="assets/ali-aljawabra.jpg" '
            'srcset="assets/ali-160.webp 160w, assets/ali-330.webp 330w, assets/ali-660.webp 660w" '
            f'sizes="{sizes}" alt="Ali Aljawabra" width="640" height="640"{extra}>')


def todo(text):
    """A visible placeholder for a fact only Ali can supply. Search the build for 'todo(' before publishing."""
    return f'<span class="todo">[TODO: {text}]</span>'


# --------------------------------------------------------------------------
# Facts that appear in more than one place
# --------------------------------------------------------------------------
# Set any of these to a string to show it; None leaves it off the page.
# e.g. AVAILABILITY = "Weekday evenings and Saturday mornings."
AVAILABILITY = None
BETWEEN_LESSONS = None   # whether you set work between lessons or send parents an update
WHY_I_TUTOR = None       # two or three sentences, in your own words, for the About page

BACKGROUND = [
    "I went to King Edward's School, Bath, where I was Head Boy. For four years I mentored younger pupils.",
    "I'm in my second year of tutoring, and I start at Durham in 2027.",
    "I have an enhanced DBS check, and I speak English and Arabic.",
]

MY_RESULTS = [
    ("A-level Philosophy", "AQA", "A*", "196/200 across both papers"),
    ("A-level Economics", "Edexcel A", "A*", "96% in Paper 3"),
    ("A-level Maths", "", "A", ""),
    ("GCSEs", "10 subjects", "8s and 9s", ""),
]


# --------------------------------------------------------------------------
# Components
# --------------------------------------------------------------------------
def a(href, text, cls="", ext=False):
    extra = ' target="_blank" rel="noopener"' if ext else ""
    c = f' class="{cls}"' if cls else ""
    sr = '<span class="sr-only"> (opens in a new tab)</span>' if ext else ""
    return f'<a{c} href="{href}"{extra}>{text}{sr}</a>'


def contact_btn(subject_slug=None):
    """The site's one main action. Subject pages pre-select their subject in the form."""
    href = f"index.html?subject={subject_slug}#contact" if subject_slug else "index.html#contact"
    return f'<a class="btn" href="{href}">Get in touch</a>'


def name_html(s):
    return s["name"].replace("&", "&amp;")


def review_html(key):
    r = REVIEWS[key]
    return (f'<figure class="quote"><blockquote><p>{esc(r["quote"], quote=False)}</p></blockquote>'
            f'<figcaption><b>{r["who"]}</b>, {r["ctx"]}</figcaption></figure>')


def faq_html(items):
    return '<div class="faq">' + "".join(
        f'<details><summary>{q}</summary><div class="answer">{ans}</div></details>' for q, ans in items) + "</div>"


def facts_html(rows, label=None):
    lab = f' aria-label="{label}"' if label else ""
    return f'<dl class="facts"{lab}>' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows) + "</dl>"


def results_table(rows, caption="My exam results"):
    """Exam results as a row of tiles: the grade large, the subject under it."""
    tiles = "".join(
        f'<div class="result"><dt>{subj}'
        f'{"<span class=sub>" + ", ".join(x for x in (board, detail) if x) + "</span>" if board or detail else ""}</dt>'
        f'<dd>{grade}</dd></div>' for subj, board, grade, detail in rows)
    return f'<dl class="results" aria-label="{caption}">{tiles}</dl>'


LEVEL_ORDER = ["A-level", "GCSE", "KS3", "Entrance"]


LEVEL_HEADINGS = {"A-level": "A-level", "GCSE": "GCSE", "KS3": "Key Stage 3", "Entrance": "Entrance exams"}


def subject_list(exclude=None):
    groups = []
    for level in LEVEL_ORDER:
        subs = [s for s in SUBJECTS if s["level"] == level and s["slug"] != exclude]
        if not subs:
            continue
        rows = "".join(
            f'<li><a href="{s["slug"]}.html"><span class="name">{name_html(s)}{s.get("suffix", "")}</span>'
            f'<span class="meta">{s["card"]}</span></a></li>' for s in subs)
        rate = TIERS[subs[0]["tier"]]["rate"]
        groups.append(f'<div class="subject-group"><h3>{LEVEL_HEADINGS[level]}<span>&pound;{rate} an hour</span></h3>'
                      f'<ul class="subjects">{rows}</ul></div>')
    return f'<div class="subject-groups">{"".join(groups)}</div>'


def price_table():
    rows = [("A-level", "A"), ("GCSE, KS3 and 11+", "G")]
    trs = "".join(f'<tr><th scope="row">{lbl}</th><td class="num">&pound;{TIERS[k]["rate"]}</td>'
                  f'<td class="num">&pound;{TIERS[k]["block"]}</td></tr>' for lbl, k in rows)
    return ('<div class="table-wrap"><table><caption class="sr-only">Prices</caption>'
            '<thead><tr><th scope="col">Level</th><th scope="col" class="num">One hour</th><th scope="col" class="num">Block of five</th></tr></thead>'
            f'<tbody>{trs}</tbody></table></div>')


PRICE_TERMS = ("Lessons are paid for in blocks of five, upfront, once we've spoken and agreed it's a good fit. "
               "Cancel before the block starts for a full refund. If you stop partway through, "
               "lessons you haven't had yet are refunded.")


def contact_form():
    opts = "".join(f'<option value="{s["slug"]}">{name_html(s)}</option>'
                   for level in LEVEL_ORDER for s in SUBJECTS if s["level"] == level)
    years = "".join(f"<option>Year {n}</option>" for n in range(5, 14))
    return f'''<form class="form" id="enquiry" action="mailto:{EMAIL}" method="post" enctype="text/plain">
  <div class="field"><label for="f-name">Your name</label>
    <input id="f-name" name="name" type="text" autocomplete="name" required></div>
  <div class="field"><label for="f-year">Student's school year</label>
    <select id="f-year" name="year" required><option value="">Choose a year</option>{years}<option>Other</option></select></div>
  <div class="field"><label for="f-subject">Subject</label>
    <select id="f-subject" name="subject" required><option value="">Choose a subject</option>{opts}<option value="not-sure">Not sure yet</option></select></div>
  <div class="field"><label for="f-phone">Phone number <span class="muted">(optional)</span></label>
    <input id="f-phone" name="phone" type="tel" autocomplete="tel"></div>
  <div class="field"><label for="f-message">Anything I should know <span class="muted">(optional)</span></label>
    <p class="hint" id="f-message-hint">For example the exam board, target grade, or exam dates.</p>
    <textarea id="f-message" name="message" aria-describedby="f-message-hint"></textarea></div>
  <div>
    <button class="btn" type="submit">Get in touch</button>
    <p class="btn-note">This opens your email app with the message filled in, ready to send.</p>
    <p class="form-status" role="status" aria-live="polite"></p>
  </div>
</form>'''


FORM_JS = """<script>
/* The form has no server. It opens the visitor's email app with a pre-filled message,
   and pre-selects the subject when arriving from a subject page (?subject=slug). */
(function () {
  var form = document.getElementById('enquiry');
  if (!form) return;
  var pick = new URLSearchParams(location.search).get('subject');
  var sel = form.querySelector('#f-subject');
  if (pick) for (var i = 0; i < sel.options.length; i++) if (sel.options[i].value === pick) sel.selectedIndex = i;
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!form.reportValidity()) return;
    var val = function (id) { return form.querySelector('#' + id).value.trim(); };
    var subject = sel.options[sel.selectedIndex].text;
    var lines = ['Name: ' + val('f-name'), "Student's year: " + val('f-year'), 'Subject: ' + subject];
    if (val('f-phone')) lines.push('Phone: ' + val('f-phone'));
    if (val('f-message')) lines.push('', val('f-message'));
    location.href = 'mailto:__EMAIL__?subject=' + encodeURIComponent('Tutoring enquiry: ' + subject)
      + '&body=' + encodeURIComponent(lines.join('\\n'));
    form.querySelector('.form-status').textContent =
      'Your email app should now be open with the message ready. If nothing happened, email __EMAIL__ directly.';
  });
})();
</script>""".replace("__EMAIL__", EMAIL)


def contact_details():
    return (f'<p>Email {a("mailto:" + EMAIL, EMAIL)}<br>'
            f'Phone or WhatsApp {a("tel:" + PHONE_TEL, PHONE)} '
            f'({a(wa_url(), "open WhatsApp", ext=True)})</p>')


def closing_section(text="Tell me the subject and school year, and I'll reply to arrange a free intro call.", subject_slug=None):
    return (f'<section class="section section-alt"><div class="wrap"><h2>Get in touch</h2>'
            f'<p class="measure">{text}</p><p>{contact_btn(subject_slug)}</p>{contact_details()}</div></section>')


NAV = [("Subjects", "index.html#subjects", None), ("Prices", "pricing.html", "pricing"),
       ("About", "about.html", "about"), ("Contact", "index.html#contact", None)]


def nav_html(current):
    links = "".join(
        f'<li><a href="{href}"' + (' aria-current="page"' if key and key == current else "") + f'>{label}</a></li>'
        for label, href, key in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="Ali Tutors, home page"><img src="assets/mark.svg" alt="" width="28" height="28"><span>Ali Tutors</span></a>
    <nav class="site-nav" aria-label="Main"><ul>{links}</ul></nav>
  </div>
</header>'''


def footer_html():
    def col(levels):
        return "".join(f'<li>{a(s["slug"] + ".html", name_html(s))}</li>' for s in SUBJECTS if s["level"] in levels)
    return f'''<footer class="site-footer">
  <div class="wrap">
    <div>
      <h2>Ali Tutors</h2>
      <p>One-to-one tutoring by Ali Aljawabra. Based in Bath, teaching online.</p>
      <p>{a("mailto:" + EMAIL, EMAIL)}<br>{a("tel:" + PHONE_TEL, PHONE)}</p>
      <p>&copy; {YEAR} Ali Aljawabra, trading as Ali Tutors.</p>
    </div>
    <div><h2>Subjects</h2><ul>{col(("A-level", "GCSE", "KS3", "Entrance"))}</ul></div>
    <div><h2>More</h2><ul>
      <li><a href="pricing.html">Prices and refunds</a></li>
      <li><a href="about.html">About Ali</a></li>
      <li><a href="terms.html">Terms</a></li>
      <li><a href="privacy.html">Privacy policy</a></li>
    </ul></div>
  </div>
</footer>'''


def head(title, desc, path, jsonld=None, noindex=False):
    url = SITE + "/" if path == "index.html" else f"{SITE}/{path}"
    t, d = esc(title), esc(desc)
    robots = ('<meta name="robots" content="noindex">\n' if noindex else
              '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">\n')
    if path == "index.html" and not noindex:
        if GSC_VERIFICATION:
            robots += f'<meta name="google-site-verification" content="{esc(GSC_VERIFICATION)}">\n'
        if BING_VERIFICATION:
            robots += f'<meta name="msvalidate.01" content="{esc(BING_VERIFICATION)}">\n'
    meta_social = "" if noindex else f'''<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Ali Tutors">
<meta property="og:locale" content="en_GB">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:image" content="{SITE}/assets/og-card.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Ali Aljawabra, GCSE and A-level tutor, Bath and online">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{SITE}/assets/og-card.jpg">
'''
    analytics = (f'<script defer src="https://cloud.umami.is/script.js" data-website-id="{esc(UMAMI_WEBSITE_ID)}"></script>\n'
                 if UMAMI_WEBSITE_ID else "")
    ld = "".join(f'<script type="application/ld+json">\n{json.dumps(j, indent=2, ensure_ascii=False)}\n</script>\n' for j in (jsonld or []))
    return f'''<!DOCTYPE html>
<!-- Generated by tools/build_site.py. Edit that file and re-run it; changes made directly here will be overwritten. -->
<html lang="en-GB">
<head>
<meta charset="utf-8">
<title>{t}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{d}">
<meta name="theme-color" content="#FBFAF7">
{robots}{meta_social}<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" type="image/svg+xml" href="assets/mark.svg">
<link rel="icon" type="image/png" sizes="512x512" href="assets/icon-512.png">
<link rel="apple-touch-icon" sizes="180x180" href="assets/icon-180.png">
<link rel="preload" href="assets/fonts/source-sans-3.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/source-serif-4-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css">
{analytics}{ld}</head>'''


EVENTS = [(CALL, "intro-call"), ("https://wa.me/", "whatsapp"), ("tel:", "phone"),
          ("mailto:", "email"), ("https://buy.stripe.com/", "book-block"), ("/#contact", "get-in-touch"),
          ("/?subject=", "get-in-touch")]


def tag_events(doc):
    """With analytics on, name the clicks that matter so they show up as events."""
    if not UMAMI_WEBSITE_ID:
        return doc
    def add(m):
        for prefix, name in EVENTS:
            if m.group(1).startswith(prefix):
                return m.group(0).replace("<a ", f'<a data-umami-event="{name}" ', 1)
        return m.group(0)
    return re.sub(r'<a [^>]*href="([^"]*)"[^>]*>', add, doc)


def absolutize(doc):
    """Make every internal link root-relative, so pages work from any path (the 404 page is
    served at whatever URL was mistyped) and nothing links to /index.html instead of /."""
    def fix(url):
        if re.match(r"(https?:|mailto:|tel:|#|/|data:)", url):
            return url
        if url == "index.html" or url.startswith(("index.html#", "index.html?")):
            return "/" + url[len("index.html"):]
        return "/" + url
    doc = re.sub(r'(href|src)="([^"]*)"', lambda m: f'{m.group(1)}="{fix(m.group(2))}"', doc)
    doc = re.sub(r'srcset="([^"]*)"',
                 lambda m: 'srcset="' + ", ".join(fix(p.strip().split(" ")[0]) + " " + p.strip().split(" ")[1]
                                                    for p in m.group(1).split(",")) + '"', doc)
    return doc


def page(path, title, desc, body, current=None, jsonld=None, noindex=False, scripts=""):
    doc = (head(title, desc, path, jsonld, noindex) + "\n<body>\n" + nav_html(current)
           + '\n<main id="main">\n' + body + "\n</main>\n" + footer_html() + "\n" + scripts + "\n</body>\n</html>\n")
    doc = tag_events(absolutize(doc))
    (OUT / path).write_text(doc, encoding="utf-8")
    print("wrote", path)


def breadcrumb_ld(trail):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(trail)]}


def crumbs(label):
    return (f'<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a>'
            f'<span aria-hidden="true">/</span><span aria-current="page">{label}</span></nav></div>')


# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------
def build_home():
    lesson_rows = [
        ("Where", "Online, over Google Meet. I'm based in Bath and teach students anywhere in the UK. I don't currently teach in person."),
        ("Length", "One hour, usually at the same time each week."),
        ("What we work on", "The student's own exam board specification and past papers, aimed at their target grade."),
        ("When", AVAILABILITY or "Tell me which days and times suit you when you get in touch, and I'll say what I have free."),
        *([("Between lessons", BETWEEN_LESSONS)] if BETWEEN_LESSONS else []),
        ("Changing a time", "Tell me as early as you can and we'll find another time within the same block."),
    ]
    faqs = [
        ("Which exam boards do you teach?",
         "<p>AQA, Edexcel and OCR for most subjects, and AQA for A-level Philosophy. Lessons follow the board the student's school uses. Each subject page lists the details.</p>"),
        ("Who should get in touch, the parent or the student?",
         "<p>Either. Parents usually get in touch for younger students; A-level students often get in touch themselves.</p>"),
        ("What happens after the intro call?",
         "<p>If we agree it's a good fit, you pay for a block of five lessons and choose the lesson times in my online calendar. There's no obligation after the call.</p>"),
        ("Do you teach in person?",
         "<p>No, all lessons are online over Google Meet.</p>"),
    ]
    body = f'''
<section class="hero hero-home">
  <div class="wrap hero-grid">
    <div>
      <h1>GCSE, A-level and 11+ tutoring, online from Bath</h1>
      <p class="lede">I'm Ali Aljawabra. I teach Maths, Science, Business Studies, Economics and Philosophy, one-to-one, to students from Year&nbsp;5 to Year&nbsp;13.</p>
      <p>{contact_btn()}</p>
    </div>
    <figure class="hero-photo">{photo("(max-width: 760px) 120px, 340px", ' fetchpriority="high"')}<figcaption>Ali Aljawabra<span>Former Head Boy, King Edward's School, Bath</span></figcaption></figure>
  </div>
  <div class="wrap">
    <dl class="glance">
      <div><dt>Price</dt><dd>&pound;{TIERS["G"]["rate"]} an hour<span>&pound;{TIERS["A"]["rate"]} for A-level</span></dd></div>
      <div><dt>Lessons</dt><dd>One hour, one-to-one<span>Online, over Google Meet</span></dd></div>
      <div><dt>Students</dt><dd>Year 5 to Year 13<span>11+, KS3, GCSE, A&#8209;level</span></dd></div>
      <div><dt>Safeguarding</dt><dd>Enhanced DBS check<span>Speaks English and Arabic</span></dd></div>
    </dl>
  </div>
</section>

<section class="section" id="subjects">
  <div class="wrap split">
    <div><h2>What I teach</h2><p class="muted small">Each subject page lists the topics, exam boards and how the exams work.</p></div>
    {subject_list()}
  </div>
</section>

<section class="section" id="about">
  <div class="wrap split">
    <div><h2>Who I am</h2></div>
    <div>
      <div class="measure">
        {"".join(f"<p>{p}</p>" for p in BACKGROUND)}
        <p>I sat my GCSEs and A-levels recently, so the specifications and mark schemes I teach from are the current ones.</p>
        <p><a href="about.html">More about me</a></p>
      </div>
      <h3 class="results-h">My exam results</h3>
      {results_table(MY_RESULTS)}
    </div>
  </div>
</section>

<section class="section section-alt" id="reviews">
  <div class="wrap">
    <h2>What parents say</h2>
    <div class="quotes">{review_html("sarah")}{review_html("claire")}</div>
  </div>
</section>

<section class="section" id="lessons">
  <div class="wrap split">
    <div><h2>How lessons work</h2></div>
    {facts_html(lesson_rows, "How lessons work")}
  </div>
</section>

<section class="section" id="price">
  <div class="wrap split">
    <div><h2>Price</h2></div>
    <div class="measure">
      {price_table()}
      <p style="margin-top:var(--s-3)">{PRICE_TERMS} The intro call is free.</p>
      <p><a href="pricing.html">Prices for each subject, and the full refund policy</a></p>
    </div>
  </div>
</section>

<section class="section" id="faq">
  <div class="wrap split">
    <div><h2>Questions</h2></div>
    {faq_html(faqs)}
  </div>
</section>

<section class="section section-alt" id="contact">
  <div class="wrap contact">
    <div>
      <h2>How to book</h2>
      <ol class="steps">
        <li><h3>Get in touch</h3><p>Use the form, or email or phone me. Tell me the subject and school year.</p></li>
        <li><h3>Free intro call</h3><p>We talk through what the student needs: subject, exam board and target grade. If you'd rather pick a time yourself, {a(CALL, "choose one in my calendar", ext=True)}.</p></li>
        <li><h3>Book a block of five</h3><p>If it's a good fit, you pay for five lessons and choose the times. You'll get the Google Meet link before the first one.</p></li>
      </ol>
      {contact_details()}
    </div>
    {contact_form()}
  </div>
</section>'''

    offers = [{"@type": "Offer", "url": f"{SITE}/{s['slug']}.html",
               "itemOffered": {"@type": "Service", "name": s["name"].replace("&amp;", "&") + " Tutoring"},
               "price": str(TIERS[s["tier"]]["rate"]), "priceCurrency": "GBP"} for s in SUBJECTS]
    business = {
        "@context": "https://schema.org", "@type": "LocalBusiness", "@id": f"{SITE}/#business", "name": "Ali Tutors",
        "description": "One-to-one GCSE, A-level, KS3 and 11+ tutoring in Maths, Science, Business Studies, Economics and Philosophy, held online via Google Meet from Bath.",
        "image": f"{SITE}/assets/ali-aljawabra.jpg", "logo": f"{SITE}/assets/icon-512.png", "url": f"{SITE}/",
        "telephone": PHONE_TEL, "email": EMAIL,
        "knowsAbout": [s["name"].replace("&amp;", "&") for s in SUBJECTS],
        "areaServed": [{"@type": "City", "name": "Bath"}, {"@type": "Country", "name": "United Kingdom"}],
        "address": {"@type": "PostalAddress", "addressLocality": "Bath", "addressCountry": "GB"},
        "priceRange": "£32-£35", "makesOffer": offers,
    }
    if SAME_AS:
        business["sameAs"] = SAME_AS
    ld = [business, {"@context": "https://schema.org", "@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/",
                     "name": "Ali Tutors", "inLanguage": "en-GB", "publisher": {"@id": f"{SITE}/#business"}}]
    page("index.html", "GCSE & A-level Tutor in Bath, Online · Ali Tutors",
         "One-to-one GCSE, A-level, KS3 and 11+ tutoring online from Bath: Maths, Science, Business Studies, Economics and Philosophy. £32 to £35 an hour.",
         body, jsonld=ld, scripts=FORM_JS)


def build_subject(s):
    t = TIERS[s["tier"]]
    nh = name_html(s)
    topics = "".join(f'<div><h3>{h}</h3><ul>{"".join(f"<li>{i}</li>" for i in items)}</ul></div>' for h, items in s["topics"])
    topics_note = f'<p class="muted small" style="margin-top:var(--s-3)">{s["topics_note"]}</p>' if s.get("topics_note") else ""
    structure = "".join(f"<p>{p}</p>" for p in s["structure"])
    lose = "".join(f"<li>{x}</li>" for x in s["lose"])
    glance = [
        ("Level", s.get("level_label") or {"A-level": "A-level, Years 12 and 13", "GCSE": "GCSE, Years 10 and 11", "KS3": "Years 7 to 9"}[s["level"]]),
        (s.get("boards_label", "Exam boards"), s["boards"]),
        ("Lessons", "One-to-one, one hour, online over Google Meet"),
        ("Price", f"&pound;{t['rate']} an hour, paid in blocks of five (&pound;{t['block']})"),
    ]
    result_rows = [(lbl, "", grade, "") for grade, lbl in s["results"]]
    review = f'<div style="margin-top:var(--s-6)">{review_html(s["review"])}</div>' if s["review"] else ""

    body = f'''
{crumbs(nh)}
<section class="hero">
  <div class="wrap">
    <h1>{s["h1"]}</h1>
    <p class="lede">{s["lede"]}</p>
    <div class="measure" style="margin:var(--s-4) 0">{facts_html(glance, "At a glance")}</div>
    <p>{contact_btn(s["slug"])}</p>
  </div>
</section>

<section class="section" id="topics">
  <div class="wrap split">
    <div><h2>What we cover</h2><p class="muted small">{s.get("topics_intro", "Lessons follow your exam board's specification. These are the main areas.")}</p></div>
    <div><div class="topic-groups">{topics}</div>{topics_note}</div>
  </div>
</section>

<section class="section">
  <div class="wrap cols">
    <div class="measure"><h2>{s["structure_h"]}</h2>{structure}</div>
    <div class="measure"><h2>{s.get("lose_h", "Where marks are often lost")}</h2><ul class="plain-list">{lose}</ul></div>
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <div><h2>{s.get("results_h", "My own results")}</h2></div>
    <div class="measure">
      <p>{s.get("results_p", HONEST_RECENT)}</p>
      {results_table(result_rows)}
      {review}
    </div>
  </div>
</section>

<section class="section" id="faq">
  <div class="wrap split">
    <div><h2>Questions</h2></div>
    {faq_html(s["faq"])}
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <div><h2>Other subjects</h2></div>
    {subject_list(exclude=s["slug"])}
  </div>
</section>

{closing_section(subject_slug=s["slug"])}'''

    plain_name = s["name"].replace("&amp;", "&")
    ld = [
        {"@context": "https://schema.org", "@type": "Service", "name": plain_name + " Tutoring", "serviceType": "Private tutoring",
         "description": s["desc"],
         "provider": {"@type": "LocalBusiness", "@id": f"{SITE}/#business", "name": "Ali Tutors", "url": SITE + "/"},
         "areaServed": [{"@type": "City", "name": "Bath"}, {"@type": "Country", "name": "United Kingdom"}],
         "offers": {"@type": "Offer", "price": str(t["rate"]), "priceCurrency": "GBP", "url": f"{SITE}/{s['slug']}.html"}},
        breadcrumb_ld([("Home", SITE + "/"), (plain_name, f"{SITE}/{s['slug']}.html")]),
    ]
    page(s["slug"] + ".html", s["title"] + " · Ali Tutors", s["desc"], body, jsonld=ld)


def build_pricing():
    rows = "".join(
        f'<tr><th scope="row">{a(s["slug"] + ".html", name_html(s))}</th>'
        f'<td class="num">&pound;{TIERS[s["tier"]]["rate"]}</td><td class="num">&pound;{TIERS[s["tier"]]["block"]}</td></tr>'
        for level in LEVEL_ORDER for s in SUBJECTS if s["level"] == level)
    policy = [
        ("Intro call", "Free, with no obligation to book afterwards."),
        ("Payment", "Blocks of five one-hour lessons, paid upfront through Stripe before the first lesson."),
        ("Changing a time", "Tell me as early as you can and we'll find another time within the same block."),
        ("Cancelling before a block starts", "Full refund."),
        ("Stopping partway through", "Lessons you haven't had yet are refunded. Lessons already taught are not."),
    ]
    body = f'''
{crumbs("Prices")}
<section class="hero">
  <div class="wrap">
    <h1>Prices</h1>
    <p class="lede">&pound;{TIERS["A"]["rate"]} an hour for A-level. &pound;{TIERS["G"]["rate"]} an hour for GCSE, KS3 and 11+. Lessons are one hour and paid for five at a time.</p>
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <div><h2>By subject</h2></div>
    <div class="table-wrap measure"><table>
      <caption class="sr-only">Price for each subject</caption>
      <thead><tr><th scope="col">Subject</th><th scope="col" class="num">One hour</th><th scope="col" class="num">Block of five</th></tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
  </div>
</section>

<section class="section" id="policy">
  <div class="wrap split">
    <div><h2>Payment and refunds</h2></div>
    <div class="measure">{facts_html(policy, "Payment and refunds")}<p style="margin-top:var(--s-3)">{a("terms.html", "Full terms")}</p></div>
  </div>
</section>

<section class="section" id="pay">
  <div class="wrap split">
    <div><h2>Paying for a block</h2></div>
    <div class="measure">
      <p>Once we've had the intro call and agreed to go ahead, pay here. You'll then choose your five lesson times.</p>
      <ul class="plain-list">
        <li>{a(TIERS["A"]["stripe"], f"Pay for an A-level block (&pound;{TIERS['A']['block']})", ext=True)}</li>
        <li>{a(TIERS["G"]["stripe"], f"Pay for a GCSE, KS3 or 11+ block (&pound;{TIERS['G']['block']})", ext=True)}</li>
      </ul>
      <p class="muted small">Payments are handled by Stripe. I never see your card details.</p>
    </div>
  </div>
</section>

{closing_section("Questions about price or timing? Tell me the subject and school year and I'll reply.")}'''
    page("pricing.html", "Prices: £32 to £35 an Hour · Ali Tutors",
         "Tutoring prices from Ali Tutors: £35 an hour for A-level and £32 an hour for GCSE, KS3 and 11+, paid in blocks of five one-hour lessons. Unused lessons are refunded.",
         body, current="pricing", jsonld=[breadcrumb_ld([("Home", SITE + "/"), ("Prices", f"{SITE}/pricing.html")])])


def build_about():
    body = f'''
{crumbs("About")}
<section class="hero">
  <div class="wrap">
    <div class="profile">
      {photo("(max-width: 760px) 160px, 220px", ' fetchpriority="high"')}
      <div class="measure">
        <h1>About Ali</h1>
        <p class="lede" style="margin-top:var(--s-3)">I'm Ali Aljawabra. I tutor GCSE, A-level, KS3 and 11+ students one-to-one over Google Meet.</p>
        {"".join(f"<p>{p}</p>" for p in BACKGROUND)}
        {f"<p>{WHY_I_TUTOR}</p>" if WHY_I_TUTOR else ""}
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <div><h2>My exam results</h2></div>
    <div class="measure"><p>{HONEST_RECENT}</p>{results_table(MY_RESULTS)}</div>
  </div>
</section>

{closing_section()}'''
    page("about.html", "About Ali Aljawabra · GCSE & A-level Tutor in Bath",
         "Ali Aljawabra: former Head Boy of King Edward's School, Bath. A*A*A at A-level, 8s and 9s in 10 GCSEs. Enhanced DBS check. Tutoring online from Bath.",
         body, current="about", jsonld=[
             {"@context": "https://schema.org", "@type": "Person", "@id": f"{SITE}/about.html#ali", "name": "Ali Aljawabra",
              "jobTitle": "Private tutor", "url": f"{SITE}/about.html", "image": f"{SITE}/assets/ali-aljawabra.jpg",
              "worksFor": {"@id": f"{SITE}/#business"}, "knowsLanguage": ["en", "ar"],
              "alumniOf": {"@type": "School", "name": "King Edward's School, Bath"},
              "knowsAbout": ["GCSE Maths", "GCSE Science", "GCSE Business Studies", "A-level Maths", "A-level Economics", "A-level Philosophy", "11+ Maths"],
              **({"sameAs": SAME_AS} if SAME_AS else {})},
             breadcrumb_ld([("Home", SITE + "/"), ("About", f"{SITE}/about.html")])])


def build_thanks():
    body = f'''
<section class="page-simple">
  <div class="wrap">
    <h1>Payment received. Now choose your lesson times</h1>
    <p>Your block of five lessons is paid. Please book all five times, ideally the same day and time each week.</p>
    <ol>
      <li>Use the calendar link below <b>five times</b>, once for each lesson.</li>
      <li>In the notes each time, write the subject and &ldquo;paid block of five&rdquo;, so I know it isn't an intro call.</li>
      <li>You'll get a confirmation for each one, and the Google Meet link before the first lesson.</li>
    </ol>
    <p>{a(CALL, "Open my calendar to choose a time", "btn", ext=True)}</p>
    <p>If no time works, reply to your payment confirmation email or call {a("tel:" + PHONE_TEL, PHONE)}.</p>
    <p><a href="index.html">Back to the home page</a></p>
  </div>
</section>'''
    page("thank-you.html", "Thank You · Ali Tutors", "Thank you for your booking.", body, noindex=True)


def build_privacy():
    global ANALYTICS_LINE
    ANALYTICS_LINE = ("This site uses Umami, a privacy-friendly analytics service, to count page visits and button clicks. "
                      "It doesn't use cookies or collect personal information." if UMAMI_WEBSITE_ID
                      else "This site does not use tracking cookies or analytics.")
    body = f'''
<section class="page-simple">
  <div class="wrap">
    <h1>Privacy policy</h1>
    <p class="muted">Last updated: December 2026</p>

    <p>This page explains what personal information is collected through alitutors.com, why, and what your rights are. This site is run by Ali Aljawabra, trading as Ali Tutors, a Bath-based private tutor.</p>

    <h2>What's collected</h2>
    <ul>
      <li><strong>The contact form:</strong> the form doesn't send anything to this website. It opens your own email app with your message filled in, so I only receive what you choose to send, as an ordinary email.</li>
      <li><strong>Booking an intro call or lesson times:</strong> your name and email address, via Google Calendar's appointment booking.</li>
      <li><strong>Paying for a block:</strong> your name, email and payment details, handled entirely by Stripe. I never see or store card details.</li>
      <li><strong>Contacting me by phone, email or WhatsApp:</strong> whatever you choose to share, such as your name, contact details and your child's subject and exam board.</li>
    </ul>

    <h2>Why it's collected</h2>
    <p>Only to arrange and deliver tutoring, and to contact you about bookings, payments and changes. It is never used for advertising or sold.</p>

    <h2>Who it's shared with</h2>
    <ul>
      <li><strong>Stripe</strong> (payments): see {a("https://stripe.com/gb/privacy", "Stripe's privacy policy", ext=True)}.</li>
      <li><strong>Google Calendar</strong> (booking): see {a("https://policies.google.com/privacy", "Google's privacy policy", ext=True)}.</li>
      <li><strong>WhatsApp</strong> (only if you message me there): see {a("https://www.whatsapp.com/legal/privacy-policy", "WhatsApp's privacy policy", ext=True)}.</li>
    </ul>
    <p>No one else receives your information. {ANALYTICS_LINE}</p>

    <h2>How long it's kept</h2>
    <p>Contact and booking details are kept only as long as needed to deliver tutoring and keep basic accounting and tax records, then deleted.</p>

    <h2>Your rights</h2>
    <p>Under UK GDPR you can ask to see, correct or delete the personal data held about you at any time. Email {a("mailto:" + EMAIL, EMAIL)}.</p>
  </div>
</section>'''
    page("privacy.html", "Privacy Policy · Ali Tutors", "Privacy policy for alitutors.com.", body, noindex=True)


def build_terms():
    body = f'''
<section class="page-simple">
  <div class="wrap">
    <h1>Terms</h1>
    <p class="muted">Last updated: December 2026</p>

    <p>These terms cover tutoring from Ali Aljawabra, trading as Ali Tutors, a Bath-based private tutor. Questions: {a("mailto:" + EMAIL, EMAIL)} or {a("tel:" + PHONE_TEL, PHONE)}.</p>

    <h2>The service</h2>
    <p>One-to-one tutoring in GCSE, A-level and KS3 subjects, and Maths for 11+ and 13+ entrance exams, held online over Google Meet. Each lesson lasts one hour and is charged at the rates on the {a("pricing.html", "prices page")}.</p>

    <h2>Booking and payment</h2>
    <ul>
      <li>You can start with a free intro call. There's no obligation to continue after it.</li>
      <li>Lessons are booked in blocks of five, paid upfront through Stripe before the first lesson.</li>
      <li>After paying, you choose your lesson times in the online calendar, ideally the same day and time each week.</li>
    </ul>

    <h2>Changing a time</h2>
    <p>Tell me as early as you can and we'll find another time within the same block.</p>

    <h2>Cancellations and refunds</h2>
    <ul>
      <li>Cancel before a block starts for a full refund.</li>
      <li>Once a block is underway, lessons not yet taken are refunded. Lessons already taught are not.</li>
    </ul>

    <h2>Your rights</h2>
    <p>Nothing in these terms affects your legal rights as a consumer.</p>

    <h2>Your information</h2>
    <p>How your personal information is handled is explained in the {a("privacy.html", "privacy policy")}.</p>
  </div>
</section>'''
    page("terms.html", "Terms · Ali Tutors", "Terms for tutoring with Ali Tutors.", body, noindex=True)


def build_404():
    body = f'''
<section class="page-simple">
  <div class="wrap">
    <h1>That page doesn't exist</h1>
    <p>The link may be out of date. These might help:</p>
    <ul>
      <li><a href="index.html">Home page</a></li>
      <li><a href="pricing.html">Prices</a></li>
      <li><a href="about.html">About Ali</a></li>
    </ul>
    <h2>Subjects</h2>
    {subject_list()}
  </div>
</section>'''
    page("404.html", "Page not found · Ali Tutors", "Page not found.", body, noindex=True)


def lastmod(page):
    """Date the file last actually changed: today if it has uncommitted changes, else its last commit date."""
    f = "docs/" + (page or "index.html")
    try:
        dirty = subprocess.run(["git", "status", "--porcelain", "--", f], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        if dirty:
            return TODAY
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", f], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        return out or TODAY
    except Exception:
        return TODAY


def build_sitemap():
    pages = ["", "pricing.html", "about.html"] + [s["slug"] + ".html" for s in SUBJECTS]
    urls = "".join(
        f"  <url>\n    <loc>{SITE}/{p}</loc>\n    <lastmod>{lastmod(p)}</lastmod>\n"
        f"    <priority>{'1.0' if p == '' else '0.8'}</priority>\n  </url>\n" for p in pages)
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n",
        encoding="utf-8")
    print("wrote sitemap.xml")


def main():
    build_home()
    for s in SUBJECTS:
        build_subject(s)
    build_pricing()
    build_about()
    build_thanks()
    build_privacy()
    build_terms()
    build_404()
    build_sitemap()


if __name__ == "__main__":
    main()
