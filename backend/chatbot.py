"""
CareerSphere multi-answer, context-aware career guidance chatbot engine.

Supports:
- Multiple topics in a single message (multi-answer cards)
- Side-by-side comparison mode ("X vs Y")
- Follow-up context resolution using `last_topic`
- Intent detection (salary, exams, degrees, roadmap, skills)
- Word-boundary regex matching so short terms like "ai" or "ca" don't false-match
"""

from __future__ import annotations

import re
from typing import Any

# Each topic defines regex patterns, rich structured info, and follow-up prompts.
TOPICS: dict[str, dict[str, Any]] = {
    "ai_ml": {
        "title": "AI / ML & Data Science",
        "icon": "fa-brain",
        "color": "#2563eb",
        "patterns": [
            r"\bai\b",
            r"artificial\s+intelligence",
            r"machine\s+learning",
            r"\bml\b",
            r"data\s+scien\w*",
            r"deep\s+learning",
            r"generative\s+ai",
            r"llm",
        ],
        "summary": "AI/ML Engineers and Data Scientists build intelligent systems, predictive models, and analytics pipelines across every industry.",
        "degrees": ["B.Tech CSE (AI/ML)", "B.Sc. Data Science & AI", "B.Sc. Statistics", "BCA + MCA"],
        "exams": ["JEE Main", "JEE Advanced", "BITSAT", "CUET", "GATE"],
        "salary": "₹8–50 LPA (freshers typically ₹6–15 LPA; top AI roles go much higher).",
        "skills": ["Python", "Statistics & Probability", "Linear Algebra", "SQL", "PyTorch / scikit-learn"],
        "roadmap": [
            "Choose Science (PCM) + Computer Science after 10th.",
            "Master Python, Math (linear algebra & probability), and DSA.",
            "Build 3–4 real ML/data projects on Kaggle or GitHub.",
            "Apply for AI/Data Science internships during 2nd–3rd year.",
        ],
        "follow_ups": ["AI Engineer salary", "Entrance exams for AI", "AI vs Software Engineering"],
    },
    "software": {
        "title": "Software Engineering & CSE",
        "icon": "fa-code",
        "color": "#1d4ed8",
        "patterns": [
            r"software\s+engineer\w*",
            r"software\s+develop\w*",
            r"web\s+develop\w*",
            r"app\s+develop\w*",
            r"\bcoding\b",
            r"\bprogramming\b",
            r"\bcse\b",
            r"\bbca\b",
            r"computer\s+science",
            r"full\s*stack",
            r"frontend|backend",
        ],
        "summary": "Software Engineers design, build, and scale web, mobile, and enterprise applications — one of the highest-demand careers globally.",
        "degrees": ["B.Tech CSE / IT", "BCA", "B.Sc. Computer Science", "MCA"],
        "exams": ["JEE Main", "JEE Advanced", "BITSAT", "VITEEE", "CUET"],
        "salary": "₹6–35 LPA in India (product companies often pay ₹12–40+ LPA for strong engineers).",
        "skills": ["Data Structures & Algorithms", "JavaScript / Python / Java", "Git & SQL", "System Design"],
        "roadmap": [
            "Learn one core language (Python, Java, or C++) plus HTML/CSS/JS.",
            "Practice problem-solving (DSA) consistently.",
            "Ship full-stack portfolio projects and deploy them live.",
            "Contribute to open source and pursue summer internships.",
        ],
        "follow_ups": ["B.Tech vs BCA", "Software Engineer salary", "AI vs Software Engineering"],
    },
    "cyber_cloud": {
        "title": "Cybersecurity & Cloud Computing",
        "icon": "fa-shield-alt",
        "color": "#0284c7",
        "patterns": [
            r"cyber\s*security",
            r"ethical\s+hack\w*",
            r"cloud\s+(computing|architect|engineer)",
            r"\bdevops\b",
            r"\baws\b",
            r"network\s+security",
        ],
        "summary": "Cybersecurity Analysts protect systems from attacks, while Cloud/DevOps Engineers run scalable infrastructure on AWS, Azure, or GCP.",
        "degrees": ["B.Tech CSE (Cybersecurity)", "B.Sc. IT", "BCA", "B.Tech IT"],
        "exams": ["JEE Main", "CUET", "GATE"],
        "salary": "₹6–32 LPA depending on certifications and hands-on experience.",
        "skills": ["Linux & Networking", "Cloud Platforms (AWS/Azure)", "Docker & Kubernetes", "Security Auditing"],
        "roadmap": [
            "Build strong foundations in networking, OS (Linux), and scripting.",
            "Practice on safe platforms like TryHackMe / Hack The Box (for security) or AWS Free Tier.",
            "Earn beginner certifications (CompTIA Security+, AWS Cloud Practitioner).",
            "Target SOC Analyst, Cloud Support, or DevOps internships.",
        ],
        "follow_ups": ["Software Engineering degrees", "Cybersecurity salary", "Roadmap for Cloud"],
    },
    "engineering_jee": {
        "title": "Engineering & JEE Preparation",
        "icon": "fa-cogs",
        "color": "#2563eb",
        "patterns": [
            r"\bjee\b",
            r"\biit\b",
            r"\bnit\b",
            r"\biiit\b",
            r"\bbitsat\b",
            r"b\.?tech",
            r"(?<!software\s)\bengineering\b",
            r"mechanical|civil|electrical|ece\b",
        ],
        "summary": "JEE Main (Jan & Apr) opens doors to NITs, IIITs, and top colleges, and qualifies you for JEE Advanced (IIT admission).",
        "degrees": ["B.Tech / B.E.", "Integrated M.Tech", "Dual Degree (B.Tech + M.Tech)"],
        "exams": ["JEE Main", "JEE Advanced", "BITSAT", "MHT-CET / KCET / WBJEE"],
        "salary": "₹5–30 LPA across core and tech branches; CSE/ECE tend to start higher.",
        "skills": ["Physics Concepts", "Organic/Inorganic/Physical Chemistry", "Problem-Solving Speed", "Mock Test Analysis"],
        "roadmap": [
            "Master NCERT fundamentals first (especially Chemistry).",
            "Practice chapter-wise PYQs (last 10 years) after every topic.",
            "Take weekly timed mock tests and maintain an error notebook.",
            "Revise formulas and weak chapters heavily in the final 2 months.",
        ],
        "follow_ups": ["AI / ML careers", "Best careers after 12th Science", "Architecture & NATA"],
    },
    "medicine_neet": {
        "title": "Medicine, MBBS & NEET UG",
        "icon": "fa-stethoscope",
        "color": "#dc2626",
        "patterns": [
            r"\bneet\b",
            r"\bmbbs\b",
            r"\bdoctor\b",
            r"\bmedical\b",
            r"\bmedicine\b",
            r"\bbds\b",
            r"\bdentist\b",
            r"\bayush\b",
            r"biology\s+career",
        ],
        "summary": "NEET UG is the single national entrance exam for MBBS, BDS, BAMS, BHMS, and many allied medical seats across India.",
        "degrees": ["MBBS (5.5 yrs)", "BDS (5 yrs)", "BAMS / BHMS", "B.Sc. Biotechnology"],
        "exams": ["NEET UG", "AIIMS / JIPMER (via NEET)", "CUET (for allied sciences)"],
        "salary": "₹6–15 LPA initially; ₹15–60+ LPA after MD/MS specialization or private practice.",
        "skills": ["NCERT Biology Mastery", "Empathy & Patience", "Precision Under Pressure", "Lifelong Learning"],
        "roadmap": [
            "Choose Science (PCB) in Class 11 & 12.",
            "Read NCERT Biology line-by-line (it accounts for ~50% of NEET).",
            "Build speed in Physics numericals and Organic/Physical Chemistry.",
            "Simulate full 3-hour 20-minute OMR mock tests regularly.",
        ],
        "follow_ups": ["Pharmacy & Nursing options", "Medical vs Engineering", "Best careers after 12th Science"],
    },
    "pharmacy_nursing": {
        "title": "Pharmacy & Nursing",
        "icon": "fa-pills",
        "color": "#059669",
        "patterns": [
            r"pharmac\w*",
            r"\bb\.?pharm\b",
            r"\bnursing\b",
            r"allied\s+health",
            r"physio\w*",
            r"dietitian|nutrition\w*",
        ],
        "summary": "Healthcare offers rewarding non-MBBS paths in pharmaceutical research, hospital nursing, physiotherapy, and clinical nutrition.",
        "degrees": ["B.Pharm (4 yrs)", "B.Sc. Nursing (4 yrs)", "BPT (Physiotherapy)", "B.Sc. Nutrition"],
        "exams": ["NEET UG", "State Pharmacy/Nursing Entrances", "GPAT (for M.Pharm)", "CUET"],
        "salary": "₹3.5–12 LPA in India; Nursing & Pharmacy also have strong international opportunities.",
        "skills": ["Biology & Chemistry", "Patient Care", "Attention to Detail", "Communication"],
        "roadmap": [
            "Complete 12th with PCB (or PCM for B.Pharm at eligible colleges).",
            "Appear for NEET / state-level or CUET entrance exams.",
            "Gain clinical hospital or lab internships during your degree.",
            "Consider M.Pharm, clinical research, or global licensing exams.",
        ],
        "follow_ups": ["MBBS & NEET guide", "Best careers after 12th Science", "Study abroad tips"],
    },
    "architecture": {
        "title": "Architecture & Urban Planning",
        "icon": "fa-drafting-compass",
        "color": "#0d9488",
        "patterns": [
            r"architect\w*",
            r"\bb\.?arch\b",
            r"\bnata\b",
            r"urban\s+plan\w*",
            r"interior\s+design\w*",
        ],
        "summary": "Architects blend engineering, sustainability, and aesthetics to design buildings, campuses, interiors, and cities.",
        "degrees": ["B.Arch (5 yrs)", "B.Plan (4 yrs)", "M.Arch / Urban Design"],
        "exams": ["NATA", "JEE Main Paper 2"],
        "salary": "₹4–20 LPA (grows substantially with independent practice or senior studio roles).",
        "skills": ["Spatial Thinking", "AutoCAD / Revit / Rhino", "Sketching", "Structural Basics"],
        "roadmap": [
            "Take Mathematics (PCM preferred) in Class 11–12.",
            "Prepare sketching, spatial aptitude, and maths for NATA / JEE Paper 2.",
            "Build a design studio portfolio and intern at architectural firms.",
            "Register with the Council of Architecture (CoA) after B.Arch.",
        ],
        "follow_ups": ["Design & NID/NIFT", "JEE preparation tips", "Architecture salary"],
    },
    "commerce_ca": {
        "title": "Commerce, CA & CS",
        "icon": "fa-calculator",
        "color": "#d97706",
        "patterns": [
            r"\bcommerce\b",
            r"chartered\s+account\w*",
            r"\bca\b",
            r"\bcs\b",
            r"company\s+secretary",
            r"\bcma\b",
            r"b\.?com",
            r"accountanc\w*|accounting",
        ],
        "summary": "Commerce opens high-trust corporate careers in auditing, taxation, compliance, accounting, and financial reporting.",
        "degrees": ["B.Com / B.Com (Hons)", "CA (ICAI)", "CS (ICSI)", "CMA (ICMAI)"],
        "exams": ["CA Foundation", "CS Executive Entrance (CSEET)", "CUET"],
        "salary": "₹7–40 LPA (qualified CAs commonly start around ₹8–12 LPA).",
        "skills": ["Accounting & Tax Law", "MS Excel & Tally", "Analytical Accuracy", "Business Ethics"],
        "roadmap": [
            "Choose Commerce (ideally with Maths) after 10th.",
            "Register for CA Foundation / CSEET right after Class 12.",
            "Pair professional exams with B.Com (Hons) from a reputed college.",
            "Complete articleship seriously — it shapes your specialization.",
        ],
        "follow_ups": ["Finance & Investment Banking", "MBA & CAT guide", "Commerce vs Science"],
    },
    "finance_ib": {
        "title": "Finance & Investment Banking",
        "icon": "fa-chart-line",
        "color": "#b45309",
        "patterns": [
            r"\bfinance\b",
            r"investment\s+bank\w*",
            r"stock\s+market",
            r"\bcfa\b",
            r"financial\s+analyst",
            r"fintech",
            r"economics?",
        ],
        "summary": "Finance professionals manage investments, valuations, M&A deals, risk, and corporate strategy in banks, funds, and startups.",
        "degrees": ["BBA Finance", "B.A. Economics (Hons)", "B.Com (Hons)", "MBA Finance", "CFA"],
        "exams": ["CUET", "IPMAT", "CAT", "GMAT", "CFA Levels I–III"],
        "salary": "₹6–60 LPA (top IB and private equity roles are among India's highest-paying).",
        "skills": ["Financial Modeling", "Valuation & Accounting", "Excel & Python", "Macroeconomics"],
        "roadmap": [
            "Build strong foundations in accounting, economics, and statistics.",
            "Learn Excel modeling and start reading annual reports & market news.",
            "Pursue CFA Level 1 during final year or early career.",
            "Intern in corporate finance, equity research, or advisory firms.",
        ],
        "follow_ups": ["CA & CS roadmap", "MBA & CAT preparation", "Best degrees for finance"],
    },
    "management_mba": {
        "title": "Business, BBA & MBA (CAT)",
        "icon": "fa-briefcase",
        "color": "#ea580c",
        "patterns": [
            r"\bmba\b",
            r"\bbba\b",
            r"\bcat\b",
            r"\biim\b",
            r"\bipmat\b",
            r"\bbusiness\b",
            r"management",
            r"marketing",
            r"entrepreneur\w*",
        ],
        "summary": "Business and management roles span product, marketing, consulting, operations, and startups — accelerated by BBA or a top MBA.",
        "degrees": ["BBA / BMS", "Integrated IPM (IIM)", "MBA / PGDM"],
        "exams": ["IPMAT", "CUET", "CAT", "XAT", "GMAT"],
        "salary": "₹5–35+ LPA (top IIM graduates average ₹20–32 LPA).",
        "skills": ["Communication & Pitching", "Data-Driven Decision Making", "Leadership", "Strategy"],
        "roadmap": [
            "Build leadership through clubs, case competitions, and internships.",
            "Target IPMAT/CUET after 12th for strong undergraduate business programs.",
            "Prepare Quantitative Ability, DILR, and VARC for CAT (ideally with 1–2 yrs work-ex).",
            "Develop real-world skills in analytics, marketing, or product management.",
        ],
        "follow_ups": ["Finance vs Management", "CAT preparation tips", "Careers in Commerce"],
    },
    "law_clat": {
        "title": "Law, LLB & CLAT",
        "icon": "fa-balance-scale",
        "color": "#7c3aed",
        "patterns": [
            r"\blaw\b",
            r"\blawyer\b",
            r"\badvocate\b",
            r"\bclat\b",
            r"\bailet\b",
            r"\bllb\b",
            r"\blegal\b",
            r"judiciar\w*",
        ],
        "summary": "Law offers dynamic careers in corporate law firms, litigation, policy, intellectual property, and the judiciary — open to any stream!",
        "degrees": ["BA LLB (5 yrs)", "BBA LLB (5 yrs)", "LLB (3 yrs after graduation)"],
        "exams": ["CLAT", "AILET", "LSAT India", "MH CET Law"],
        "salary": "₹5–30+ LPA (Tier-1 corporate law firms start around ₹14–18 LPA).",
        "skills": ["Critical Reading", "Legal Reasoning", "Argumentation & Writing", "Research"],
        "roadmap": [
            "Any stream (Arts, Commerce, Science) works after 10th.",
            "Build daily reading habits (editorials, legal current affairs) for CLAT.",
            "Participate in moot courts, debates, and Model UNs.",
            "Intern at law firms, NGOs, and courts every semester.",
        ],
        "follow_ups": ["Arts stream careers", "Law vs Civil Services", "CLAT exam tips"],
    },
    "psychology": {
        "title": "Psychology & Mental Health",
        "icon": "fa-heart",
        "color": "#db2777",
        "patterns": [
            r"psycholog\w*",
            r"therapist",
            r"counsel\w*",
            r"mental\s+health",
            r"behavioral\s+science",
        ],
        "summary": "Psychologists work in clinical care, schools, corporate HR/UX research, and sports — a rapidly growing field in India.",
        "degrees": ["B.A. / B.Sc. Psychology", "M.A. / M.Sc. Psychology", "M.Phil / RCI-recognized Clinical Track"],
        "exams": ["CUET", "University Entrances", "GATE Psychology"],
        "salary": "₹4–20+ LPA (higher in UX research, organizational psychology, and private practice).",
        "skills": ["Active Listening & Empathy", "Research Methods & Statistics", "Assessment", "Ethics"],
        "roadmap": [
            "Take Psychology or Humanities/Science in Class 11–12.",
            "Pursue a strong B.A./B.Sc. Psychology (research & stats matter!).",
            "Specialize in Clinical, Counseling, Organizational, or UX Psychology at Master's level.",
            "Gain supervised clinical or HR/research internships early.",
        ],
        "follow_ups": ["Careers in Arts", "UX Design & Research", "Psychology salary"],
    },
    "journalism_media": {
        "title": "Journalism, Media & Content",
        "icon": "fa-newspaper",
        "color": "#9333ea",
        "patterns": [
            r"journalis\w*",
            r"\bmedia\b",
            r"mass\s+comm\w*",
            r"content\s+writ\w*",
            r"film\s*mak\w*",
            r"\bpr\b|public\s+relations",
        ],
        "summary": "Media careers span digital journalism, filmmaking, advertising, podcasts, PR, and brand storytelling.",
        "degrees": ["B.A. Journalism / BJMC", "BMM", "M.A. Mass Communication"],
        "exams": ["CUET", "IIMC Entrance", "Symbiosis SET", "XIC OET"],
        "salary": "₹4–25 LPA (grows quickly with strong portfolio, niche, and digital skills).",
        "skills": ["Storytelling & Writing", "Video/Audio Editing", "Fact-Checking & Research", "SEO & Social Media"],
        "roadmap": [
            "Start a blog, newsletter, YouTube channel, or college magazine column.",
            "Pursue BJMC/BMM with hands-on media labs.",
            "Learn video editing, data journalism, and digital analytics.",
            "Intern at newsrooms, agencies, or digital publishers.",
        ],
        "follow_ups": ["Design & Creative careers", "Arts stream options", "Law & Journalism"],
    },
    "design": {
        "title": "UI/UX & Creative Design",
        "icon": "fa-palette",
        "color": "#e11d48",
        "patterns": [
            r"\bdesign\w*",
            r"\bui\b",
            r"\bux\b",
            r"\bnid\b",
            r"\bnift\b",
            r"\bceed\b|\buceed\b",
            r"fashion",
            r"graphic",
            r"animation",
            r"product\s+design",
        ],
        "summary": "Designers shape digital apps (UI/UX), physical products, graphics, fashion, and brand experiences — portfolio matters more than stream!",
        "degrees": ["B.Des (UI/UX, Product, Fashion)", "BFA (Fine Arts)", "M.Des"],
        "exams": ["UCEED", "NID DAT", "NIFT", "CEED (PG)"],
        "salary": "₹5–30 LPA (Product & UI/UX Designers at tech companies earn very strong packages).",
        "skills": ["Figma & Prototyping", "Design Thinking", "User Research", "Visual Hierarchy & Typography"],
        "roadmap": [
            "Practice sketching, visual observation, and creative problem-solving.",
            "Learn Figma and redesign 2–3 real apps/websites as case studies.",
            "Build a clean Behance/portfolio site documenting your design process.",
            "Prepare specifically for UCEED / NID DAT / NIFT aptitude tests.",
        ],
        "follow_ups": ["Design vs Software Engineering", "UI/UX salary", "Architecture & NATA"],
    },
    "upsc_govt": {
        "title": "Civil Services (UPSC) & Govt Exams",
        "icon": "fa-landmark",
        "color": "#4f46e5",
        "patterns": [
            r"\bupsc\b",
            r"\bias\b",
            r"\bips\b",
            r"\bifs\b",
            r"civil\s+service\w*",
            r"govt\s+(job|exam)\w*",
            r"government\s+(job|exam)\w*",
            r"\bssc\b",
            r"\bbanking\s+exam\w*",
        ],
        "summary": "Civil Services (IAS/IPS/IFS) offer unmatched public impact and leadership. You can graduate in ANY stream before appearing for UPSC.",
        "degrees": ["Any Bachelor's Degree (BA, B.Sc., B.Tech, B.Com)"],
        "exams": ["UPSC CSE", "State PSC", "SSC CGL", "IBPS / RBI Grade B"],
        "salary": "Pay Level 10+ (approx. ₹7–15+ LPA initially plus housing, allowances, and high stability).",
        "skills": ["Current Affairs Analysis", "Structured Answer Writing", "Ethics & Judgment", "Consistency"],
        "roadmap": [
            "Complete a graduation degree you genuinely enjoy (strong backup option!).",
            "Build NCERT basics (Class 6–12) in History, Polity, Geography, Economy.",
            "Read one quality newspaper daily and make concise notes.",
            "Practice Prelims MCQs and Mains timed answer writing.",
        ],
        "follow_ups": ["Law vs Civil Services", "Best graduation for UPSC", "Arts stream options"],
    },
    "defence": {
        "title": "Defence Services (NDA / CDS)",
        "icon": "fa-fighter-jet",
        "color": "#334155",
        "patterns": [
            r"\bnda\b",
            r"\bcds\b",
            r"\bafcat\b",
            r"defen[cs]e",
            r"\barmy\b|\bnavy\b|air\s*force",
        ],
        "summary": "Join the Indian Army, Navy, or Air Force as an officer right after 12th (NDA) or after graduation (CDS/AFCAT).",
        "degrees": ["B.Sc. / B.Tech / B.A. via NDA", "Any Graduation for CDS/AFCAT"],
        "exams": ["NDA (after 12th)", "CDS", "AFCAT", "SSB Interview"],
        "salary": "₹10–25+ LPA equivalent including allowances, housing, medical, and pension benefits.",
        "skills": ["Physical Fitness", "Officer-Like Qualities (OLQs)", "General Awareness", "Leadership"],
        "roadmap": [
            "Maintain consistent physical fitness (running, pushups, stamina).",
            "For Air Force / Navy via NDA, choose PCM in Class 11–12.",
            "Prepare Mathematics & General Ability Test (GAT) for NDA written.",
            "Work on communication, teamwork, and confidence for the 5-day SSB interview.",
        ],
        "follow_ups": ["After 12th Science options", "UPSC Civil Services", "NDA vs Engineering"],
    },
    "streams_10th": {
        "title": "Choosing a Stream After 10th",
        "icon": "fa-layer-group",
        "color": "#7c3aed",
        "patterns": [
            r"after\s+10\w*",
            r"which\s+stream",
            r"choose\s+(a\s+)?stream",
            r"select\s+(a\s+)?stream",
            r"science\s+(or|vs)\s+commerce",
            r"commerce\s+(or|vs)\s+arts",
            r"arts\s+(or|vs)\s+science",
            r"\b10th\b",
            r"\bstream\b",
        ],
        "summary": "Your stream after 10th should match your strengths and curiosity — not peer pressure.",
        "degrees": [
            "Science (PCM/PCB) → Engineering, Medicine, AI, Architecture, Research",
            "Commerce → CA, Finance, BBA, Economics, Investment Banking",
            "Arts / Humanities → Law, Psychology, Journalism, Design, UPSC",
        ],
        "exams": ["Use our Stream Selector Quiz for a personalised score!"],
        "salary": "Every stream has high-earning careers; mastery and demand matter most.",
        "skills": ["Self-Assessment", "Long-Term Goal Mapping", "Awareness of Entrance Exams"],
        "roadmap": [
            "Science keeps the widest set of doors open (you can still switch to Law/MBA/Design later).",
            "Commerce + Maths is the gold-standard combo for finance, CA, economics, and MBA.",
            "Arts gives you a head start in Law (CLAT), UPSC, Psychology, Journalism, and Design.",
            "Take the 5-question Stream Selector Quiz in CareerSphere to see your best fit!",
        ],
        "follow_ups": ["Careers after 12th Science", "Careers in Commerce", "Careers in Arts"],
    },
    "after_12th": {
        "title": "Top Careers After 12th",
        "icon": "fa-graduation-cap",
        "color": "#059669",
        "patterns": [
            r"after\s+12\w*",
            r"\b12th\b",
            r"best\s+career\w*",
            r"top\s+career\w*",
            r"career\s+option\w*",
        ],
        "summary": "After 12th, choose a degree aligned with both your stream and practical skills — and check entrance exam deadlines early.",
        "degrees": [
            "Science: B.Tech, MBBS, BCA, B.Arch, B.Pharm, B.Sc. Data Science",
            "Commerce: B.Com (Hons), BBA, CA, CS, IPM (IIM)",
            "Arts: BA LLB, B.A. Psychology, BJMC, B.Des, B.A. Economics",
        ],
        "exams": ["JEE / NEET", "CUET", "CLAT", "IPMAT", "NATA / UCEED"],
        "salary": "Ranges from ₹4–50+ LPA depending on degree, college, and practical skills.",
        "skills": ["Portfolio / Projects", "Internships", "Communication", "Domain Depth"],
        "roadmap": [
            "Shortlist 2–3 career directions rather than picking just by trend.",
            "Apply to multiple entrance exams (including CUET as a strong backup).",
            "Use the Degree Finder module to compare fees, duration, and exams.",
            "Focus on internships and skill-building from Year 1 of college.",
        ],
        "follow_ups": ["AI / ML careers", "Commerce & CA roadmap", "Scholarships & Study Abroad"],
    },
    "scholarships_abroad": {
        "title": "Scholarships & Study Abroad",
        "icon": "fa-globe",
        "color": "#0891b2",
        "patterns": [
            r"scholarships?",
            r"study\s+abroad",
            r"\babroad\b",
            r"\bielts\b|\btoefl\b|\bgre\b|\bgmat\b|\bsat\b",
            r"financial\s+aid",
            r"masters?\s+abroad",
        ],
        "summary": "Studying abroad or earning scholarships requires early planning around academics, standardized tests, essays, and financial budgets.",
        "degrees": ["BS / B.Tech Abroad", "MS / MSc", "MBA", "MIM"],
        "exams": ["IELTS / TOEFL", "SAT (UG)", "GRE / GMAT (PG)"],
        "salary": "Varies widely by country — compare tuition vs post-study work visa & ROI.",
        "skills": ["Strong GPA", "SOP / Essay Writing", "Extracurriculars & Research", "Financial Planning"],
        "roadmap": [
            "In India: check NSP (National Scholarship Portal), INSPIRE, and state/merit scholarships.",
            "Abroad: start test prep (IELTS/SAT/GRE) 10–12 months before application deadlines.",
            "Compare total ROI across destinations (US, UK, Germany, Canada, Singapore, Australia).",
            "Apply for need-based and merit-based university waivers early.",
        ],
        "follow_ups": ["AI / ML careers", "MBA & CAT guide", "Study tips & exam prep"],
    },
    "study_tips": {
        "title": "Study Tips & Exam Strategy",
        "icon": "fa-book-open",
        "color": "#16a34a",
        "patterns": [
            r"study\s+tip\w*",
            r"how\s+to\s+prepare",
            r"how\s+to\s+study",
            r"time\s+table|timetable",
            r"exam\s+prep\w*",
            r"focus|concentrat\w*|procrastinat\w*",
        ],
        "summary": "Consistent active recall, spaced repetition, and mock-test analysis beat long passive reading sessions every time.",
        "degrees": [],
        "exams": [],
        "salary": "",
        "skills": ["Active Recall", "Pomodoro (50/10 or 25/5)", "Error Notebook", "Sleep & Consistency"],
        "roadmap": [
            "Study the hardest subject during your highest-energy hours.",
            "Close the book and teach/write concepts from memory (active recall).",
            "Use 2-day, 7-day, and 30-day revision cycles (spaced repetition).",
            "Analyze every wrong mock-test question — that's where marks actually jump.",
        ],
        "follow_ups": ["JEE preparation tips", "NEET preparation tips", "CLAT exam tips"],
    },
}

INTENT_PATTERNS = {
    "salary": re.compile(r"\b(salary|salaries|package|pay|earn|income|lpa|ctc)\b", re.I),
    "exams": re.compile(r"\b(exam|exams|entrance|test|tests|eligibility|crack|cutoff)\b", re.I),
    "degrees": re.compile(r"\b(degree|degrees|course|courses|college|colleges|study|b\.?tech|b\.?sc|b\.?com|ba)\b", re.I),
    "roadmap": re.compile(r"\b(roadmap|step|steps|start|begin|become|path|how to|guide|plan|prepare)\b", re.I),
    "skills": re.compile(r"\b(skill|skills|learn|tool|tools|tech|stack|requirement)\b", re.I),
    "compare": re.compile(r"\b(vs\.?|versus|compare|comparison|difference|better|between)\b", re.I),
}

GREETING_RE = re.compile(r"^\s*(hi|hello|hey|hii+|namaste|good\s+(morning|afternoon|evening)|yo|sup)\b[!.\s]*$", re.I)
THANKS_RE = re.compile(r"\b(thank\s*you|thanks|thx|awesome|great|helpful|bye|goodbye)\b", re.I)


def _match_topics(text: str) -> list[tuple[str, int]]:
    scored: list[tuple[str, int]] = []
    for key, topic in TOPICS.items():
        score = 0
        for pat in topic["patterns"]:
            matches = re.findall(pat, text, flags=re.I)
            if matches:
                score += len(matches) * 2
        if score > 0:
            scored.append((key, score))
    scored.sort(key=lambda item: item[1], reverse=True)
    return scored


def _detect_intents(text: str) -> list[str]:
    return [name for name, pat in INTENT_PATTERNS.items() if pat.search(text)]


def _build_topic_card(key: str, intents: list[str]) -> dict[str, Any]:
    t = TOPICS[key]
    points: list[str] = []

    if "salary" in intents and t["salary"]:
        points.append(f"Salary: {t['salary']}")
    if "exams" in intents and t["exams"]:
        points.append(f"Entrance Exams: {', '.join(t['exams'])}")
    if "degrees" in intents and t["degrees"]:
        points.append(f"Top Degrees: {', '.join(t['degrees'])}")
    if "skills" in intents and t["skills"]:
        points.append(f"Key Skills: {', '.join(t['skills'])}")
    if "roadmap" in intents and t["roadmap"]:
        points.extend(t["roadmap"][:4])

    # If no specific intent or sparse points, fill a well-rounded snapshot
    if not points:
        if t["degrees"]:
            points.append(f"Top Degrees: {', '.join(t['degrees'][:3])}")
        if t["exams"]:
            points.append(f"Entrance Exams: {', '.join(t['exams'][:4])}")
        if t["skills"]:
            points.append(f"Core Skills: {', '.join(t['skills'][:4])}")
        if t["salary"]:
            points.append(f"Salary Range: {t['salary']}")

    return {
        "topic": t["title"],
        "key": key,
        "icon": t["icon"],
        "color": t["color"],
        "summary": t["summary"],
        "points": points[:5],
        "exams": t["exams"][:4],
        "degrees": t["degrees"][:4],
        "salary": t["salary"],
        "skills": t["skills"][:5],
        "next_step": t["roadmap"][0] if t["roadmap"] else "",
    }


def _plain_text_from_cards(cards: list[dict[str, Any]], mode: str) -> str:
    if mode == "compare" and len(cards) >= 2:
        names = " vs ".join(c["topic"] for c in cards[:3])
        header = f"Quick comparison — {names}:\n\n"
    elif mode == "multi":
        header = f"Here are answers covering {len(cards)} topics from your question:\n\n"
    else:
        header = ""

    sections = []
    for c in cards:
        lines = [f"{c['topic']}: {c['summary']}"]
        for p in c["points"]:
            lines.append(f"• {p}")
        sections.append("\n".join(lines))
    return header + "\n\n".join(sections)


def generate_chat_response(question: str, last_topic: str | None = None) -> dict[str, Any]:
    text = (question or "").strip()
    if not text:
        return {
            "answer": "Please type a question about careers, streams, exams, degrees, or salaries!",
            "answers": [],
            "follow_ups": ["Which stream after 10th?", "AI vs Software Engineering", "Top careers in Commerce"],
            "detected_topics": [],
            "last_topic": last_topic,
            "mode": "fallback",
        }

    # Greetings
    if GREETING_RE.match(text):
        return {
            "answer": "Hello! I'm your CareerSphere AI Assistant. You can ask me single questions, multiple topics at once (e.g. \"Tell me about AI, JEE, and CLAT\"), or comparisons (e.g. \"Science vs Commerce\").",
            "answers": [],
            "follow_ups": [
                "Best careers after 12th Science",
                "Compare AI vs Software Engineering",
                "Tell me about CA, Law and Design",
                "Which stream should I choose after 10th?",
            ],
            "detected_topics": [],
            "last_topic": last_topic,
            "mode": "greeting",
        }

    # Thanks / goodbye
    if THANKS_RE.search(text) and not _match_topics(text):
        return {
            "answer": "You're welcome! Whenever you want to compare careers, check entrance exams, or build a roadmap, just ask. All the best for your future!",
            "answers": [],
            "follow_ups": ["Compare Science vs Commerce", "Study tips & exam prep", "Scholarships & study abroad"],
            "detected_topics": [],
            "last_topic": last_topic,
            "mode": "greeting",
        }

    intents = _detect_intents(text)
    matched = _match_topics(text)

    # Context follow-up: user asked e.g. "what is the salary?" or "exams?" without repeating topic
    if not matched and last_topic and last_topic in TOPICS:
        if intents or len(text.split()) <= 5:
            matched = [(last_topic, 1)]
            if not intents:
                intents = ["roadmap", "skills"]

    if not matched:
        return {
            "answer": "I can give detailed, multi-topic answers on careers, streams, exams, degrees, salaries, and study roadmaps. Try asking about one or more areas below!",
            "answers": [],
            "follow_ups": [
                "Tell me about AI, JEE, and NEET",
                "Compare Commerce vs Arts",
                "How to become a Designer or Lawyer?",
                "Study tips & scholarships",
            ],
            "detected_topics": [],
            "last_topic": last_topic,
            "mode": "fallback",
        }

    selected_keys = [k for k, _ in matched[:4]]
    is_compare = "compare" in intents and len(selected_keys) >= 2
    mode = "compare" if is_compare else ("multi" if len(selected_keys) >= 2 else "single")

    cards = [_build_topic_card(k, intents) for k in selected_keys]
    answer_text = _plain_text_from_cards(cards, mode)

    # Deduplicated contextual follow-ups
    follow_ups: list[str] = []
    primary = TOPICS[selected_keys[0]]
    if len(selected_keys) == 1:
        if "salary" not in intents and primary["salary"]:
            follow_ups.append(f"{primary['title']} salary")
        if "exams" not in intents and primary["exams"]:
            follow_ups.append(f"Entrance exams for {primary['title']}")
        if "roadmap" not in intents and primary["roadmap"]:
            follow_ups.append(f"Roadmap for {primary['title']}")
        for f in primary["follow_ups"]:
            if f not in follow_ups:
                follow_ups.append(f)
    else:
        for k in selected_keys[:3]:
            title = TOPICS[k]["title"]
            if "salary" not in intents and TOPICS[k]["salary"]:
                follow_ups.append(f"Compare salaries: {title}")
            else:
                follow_ups.append(f"Roadmap for {title}")
        if not is_compare:
            follow_ups.append(f"Compare {TOPICS[selected_keys[0]]['title']} vs {TOPICS[selected_keys[1]]['title']}")

    return {
        "answer": answer_text,
        "answers": cards,
        "follow_ups": follow_ups[:4],
        "detected_topics": [c["topic"] for c in cards],
        "last_topic": selected_keys[0],
        "mode": mode,
    }
