"""
JobAgent AI — Local Backend
Groq AI + Gmail API + WeasyPrint PDF resume
"""

import os, json, base64, re, traceback, time
from pathlib import Path
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from flask import Flask, request, jsonify, send_from_directory
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder="static", template_folder="templates")

SCOPES     = ["https://www.googleapis.com/auth/gmail.send","https://www.googleapis.com/auth/gmail.readonly"]
TOKEN_FILE = Path("token.json")
CREDS_FILE = Path("credentials.json")
SENDER     = "zay.taha@gmail.com"
GROQ_KEY   = os.environ.get("GROQ_KEY", "")
JSEARCH_KEY = os.environ.get("JSEARCH_KEY", "")
HUNTER_KEY  = os.environ.get("HUNTER_KEY", "")

def ai(prompt):
    client = Groq(api_key=GROQ_KEY)
    resp = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role":"user","content":prompt}],
        temperature=0.7,
    )
    text = resp.choices[0].message.content.strip()
    text = re.sub(r"^```(?:json)?", "", text)
    text = re.sub(r"```$", "", text)
    return text.strip()

def gmail():
    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDS_FILE.exists():
                return None, "credentials.json not found"
            flow = InstalledAppFlow.from_client_secrets_file(CREDS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json())
    return build("gmail", "v1", credentials=creds), None

def build_resume(summary, job_title):
    return """<!DOCTYPE html><html><head><meta charset="UTF-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Arial,sans-serif;color:#1a1a1a;font-size:12px;line-height:1.5;padding:32px}
h1{font-size:20px;font-weight:700;margin-bottom:2px}
.sub{font-size:12px;color:#444;margin-bottom:2px}
.contact{font-size:11px;color:#666;margin-bottom:14px}
hr{border:none;border-top:1.5px solid #1a1a1a;margin-bottom:12px}
.thin{border:none;border-top:0.5px solid #ddd;margin:8px 0}
.sec{margin-bottom:14px}
.sec-title{font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:7px}
.summary{background:#f8fdf9;border-left:3px solid #2d7a45;padding:8px 12px;margin-bottom:14px;font-size:12px;line-height:1.6}
.entry{margin-bottom:9px}
.row{display:flex;justify-content:space-between}
.etitle{font-size:12px;font-weight:600}
.date{font-size:11px;color:#666}
.esub{font-size:11px;color:#444;font-style:italic;margin-bottom:3px}
ul{list-style:none;padding:0}
li{font-size:11.5px;color:#333;padding-left:12px;position:relative;margin-bottom:2px}
li::before{content:"--";position:absolute;left:0;color:#888}
.sgrid{display:grid;grid-template-columns:130px 1fr;gap:4px 10px}
.scat{font-size:11px;font-weight:600;color:#444}
.sval{font-size:11px;color:#333}
.cgrid{display:grid;grid-template-columns:1fr 1fr;gap:3px 20px}
.citem{font-size:11px;color:#333;padding-left:12px;position:relative}
.citem::before{content:"--";position:absolute;left:0;color:#888}
</style></head><body>
<h1>Zaynab Taha</h1>
<div class="sub">Junior AI/ML Developer - Data Analyst - MSc Artificial Intelligence Candidate</div>
<div class="contact">Dhahran, Saudi Arabia - Canadian Citizen - linkedin.com/in/zaynab-taha - zay.taha@gmail.com - Arabic (Native) - English (IELTS 7.0)</div>
<hr/>
<div class="summary">""" + summary + """</div>
<div class="sec"><div class="sec-title">Education</div>
<div class="entry"><div class="row"><div class="etitle">MSc Interdisciplinary Artificial Intelligence</div><div class="date">2025-Present</div></div>
<div class="esub">University of Ottawa, Canada - Part-time Online</div>
<ul><li>Coursework: Foundations of Machine Learning, System Optimization</li></ul></div>
<hr class="thin"/>
<div class="entry"><div class="row"><div class="etitle">BSc Information Technology</div><div class="date">2021-2025</div></div>
<div class="esub">Prince Mohammed Bin Fahd University, Dhahran, Saudi Arabia</div>
<ul><li>Database Systems, Business Intelligence, Network Security, Cloud Computing, Software Engineering, ERP Systems, Data Structures</li></ul></div></div>
<div class="sec"><div class="sec-title">Technical Experience</div>
<div class="entry"><div class="row"><div class="etitle">Junior AI/ML Developer</div><div class="date">2024-Present</div></div>
<div class="esub">Optvance - Part-time Remote</div>
<ul><li>Built ML pipeline for gas lift optimization in oil and gas using Python and supervised learning</li>
<li>Wrote data preprocessing scripts to clean and structure production sensor data</li>
<li>Contributed to deployment documentation and testing across multiple client projects</li></ul></div>
<hr class="thin"/>
<div class="entry"><div class="row"><div class="etitle">AI Developer and Co-Inventor</div><div class="date">2023-Present</div></div>
<div class="esub">DTH Technology SARL - Part-time</div>
<ul><li>Co-invented 4 USPTO patent applications in agricultural tech, energy, and industrial safety</li>
<li>Built full-stack AI farm OS with PostgreSQL, voice NLP, WhatsApp parsing, and Claude AI API</li>
<li>Designed and deployed company technology portfolio website (HTML/CSS/JavaScript)</li></ul></div>
<hr class="thin"/>
<div class="entry"><div class="row"><div class="etitle">IT Support Intern</div><div class="date">Summer 2024</div></div>
<div class="esub">Honeywell - Dhahran, Saudi Arabia</div>
<ul><li>Reimaged and configured enterprise workstations with OS installation and software deployment</li>
<li>Diagnosed and resolved technical issues for 10+ employees daily</li>
<li>Documented IT procedures and participated in cross-functional operations meetings</li></ul></div></div>
<div class="sec"><div class="sec-title">Technical Skills</div>
<div class="sgrid">
<div class="scat">Languages</div><div class="sval">Python, Java, SQL, HTML, CSS, JavaScript</div>
<div class="scat">ML and Data</div><div class="sval">scikit-learn, pandas, NumPy, supervised learning, classification, regression, data cleaning, feature engineering</div>
<div class="scat">Databases</div><div class="sval">PostgreSQL, SQLite, Supabase, database schema design, SQL queries</div>
<div class="scat">Cloud and Systems</div><div class="sval">Cloud architecture (IaaS/PaaS/SaaS), OS administration, process and memory management</div>
<div class="scat">Web and Mobile</div><div class="sval">Web development, REST APIs, mobile UI design, app lifecycle</div>
<div class="scat">Networking</div><div class="sval">Network administration, network security, threat analysis, firewall configuration</div>
<div class="scat">Tools</div><div class="sval">ERP systems, Business Intelligence, Git/GitHub, Linux/Ubuntu, Power BI, Microsoft 365, IBM SPSS Modeler</div>
</div></div>
<div class="sec"><div class="sec-title">Certifications</div>
<div class="cgrid">
<div class="citem">Supervised Learning with scikit-learn - DataCamp (2025)</div>
<div class="citem">Generative AI Engineering - IBM (2025)</div>
<div class="citem">AI for Everyone - DeepLearning.AI (2025)</div>
<div class="citem">Cybersecurity Threat Vectors - Microsoft (2025)</div>
<div class="citem">Healthcare IT Support - Johns Hopkins (2025)</div>
<div class="citem">Blockchain Foundations - Coursera/ConsenSys (2024)</div>
</div></div>
<div class="sec"><div class="sec-title">Intellectual Property</div>
<ul><li>Co-inventor on 4 USPTO patent applications (pending) in agricultural technology, renewable energy, and industrial safety - filed 2023-2024 under DTH Technology SARL</li></ul>
</div></body></html>"""

@app.route("/")
def index():
    from flask import make_response, Response
    html = Path("static/index.html").read_text(encoding="utf-8")
    resp = Response(html, mimetype="text/html")
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    resp.headers["Pragma"] = "no-cache"
    resp.headers["Expires"] = "0"
    return resp

@app.route("/api/status")
def status():
    svc, err = gmail()
    return jsonify({"gmail_ready": svc is not None, "error": err, "sender": SENDER})

def find_company_email(company_name, apply_link=""):
    import requests as req
    try:
        domain = ""
        if apply_link:
            from urllib.parse import urlparse
            parsed = urlparse(apply_link)
            host = parsed.netloc.lower().replace("www.","")
            if not any(b in host for b in ["linkedin","indeed","glassdoor","ziprecruiter","monster","dice","greenhouse","lever","workday","taleo","icims"]):
                domain = host
        if not domain:
            clean = re.sub(r"[^a-zA-Z0-9]","", company_name.lower())
            domain = f"{clean}.com"
        try:
            r = req.get("https://api.hunter.io/v2/domain-search", params={
                "domain": domain,
                "api_key": HUNTER_KEY,
                "limit": 5,
            }, timeout=6)
            emails = r.json().get("data", {}).get("emails", [])
            for e in emails:
                val = e.get("value","")
                if any(k in val.lower() for k in ["hr","recruit","talent","career","hiring","people","jobs"]):
                    return val
            if emails:
                return emails[0]["value"]
        except:
            pass
        return f"careers@{domain}"
    except:
        clean = re.sub(r"[^a-zA-Z0-9]","", company_name.lower())[:20]
        return f"careers@{clean}.com"

@app.route("/api/scrape", methods=["POST"])
def scrape_jobs():
    try:
        import subprocess, sys
        subprocess.Popen([sys.executable, "scraper.py"])
        return jsonify({"message": "Scraper started — check scraped_jobs.json in ~60 seconds"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/jobs", methods=["POST"])
def find_jobs():
    try:
        scraped_file = Path("scraped_jobs.json")
        print(f"Checking {scraped_file}: exists={scraped_file.exists()}")
        if scraped_file.exists():
            with open(scraped_file, "r", encoding="utf-8") as f:
                scraped = json.load(f)
            print(f"Scraped jobs: {len(scraped)}")
            if scraped:
                return jsonify({"jobs": scraped, "source": "scraped"})

        import requests as req
        queries = [
            "junior machine learning engineer remote",
            "entry level data scientist remote",
            "junior AI developer remote",
            "data analyst Saudi Arabia Bahrain",
            "junior software developer Python remote",
            "IT support specialist Saudi Arabia",
        ]
        jobs = []
        job_id = 1

        import concurrent.futures
        def fetch_query(q):
            return req.get(
                "https://jsearch.p.rapidapi.com/search",
                headers={
                    "x-rapidapi-host": "jsearch.p.rapidapi.com",
                    "x-rapidapi-key": JSEARCH_KEY,
                },
                params={"query": q, "num_pages": "1", "page": "1", "date_posted": "month"},
                timeout=25
            ).json()

        try:
            with concurrent.futures.ThreadPoolExecutor(max_workers=6) as executor:
                futures = {executor.submit(fetch_query, q): q for q in queries}
                results = []
                for future in concurrent.futures.as_completed(futures, timeout=30):
                    try:
                        results.append(future.result())
                    except:
                        pass
        except Exception as e:
            return jsonify({"error": f"Job search failed: {str(e)}"}), 500

        for data in results:
            for j in data.get("data", [])[:4]:
                company = j.get("employer_name", "").strip()
                SKIP_COMPANIES = ["wfh","work from home","remote","n/a","na","","the elite job","elitejob","jobsora","jobberman","naukri","bayt","glassdoor","indeed","linkedin","ziprecruiter","monster","careerjet","simplyhired"]
                if not company or company.lower().strip() in SKIP_COMPANIES or any(x in company.lower() for x in ["elite job","job board","staffing agency","recruitment agency"]):
                    continue
                apply_link  = j.get("job_apply_link","")
                apply_email = j.get("employer_email") or ""
                employer_website = j.get("employer_website","") or ""
                domain = ""
                if employer_website:
                    from urllib.parse import urlparse
                    domain = urlparse(employer_website).netloc.replace("www.","")
                if not domain and apply_link:
                    from urllib.parse import urlparse
                    host = urlparse(apply_link).netloc.replace("www.","")
                    if not any(b in host for b in ["linkedin","indeed","glassdoor","ziprecruiter","monster","greenhouse","lever","workday","taleo","icims","jobvite"]):
                        domain = host
                if not apply_email and domain:
                    apply_email = f"careers@{domain}"
                elif not apply_email:
                    clean = re.sub(r'[^a-zA-Z0-9]','', company.lower())[:20]
                    apply_email = f"careers@{clean}.com"

                city    = j.get("job_city","") or ""
                country = j.get("job_country","") or ""
                location = ", ".join(filter(None, [city, country])) or "Remote"
                min_sal = j.get("job_min_salary")
                max_sal = j.get("job_max_salary")
                currency = j.get("job_salary_currency","") or "USD"
                if min_sal and max_sal:
                    salary = f"{int(min_sal):,}–{int(max_sal):,} {currency}/yr"
                elif min_sal:
                    salary = f"{int(min_sal):,}+ {currency}/yr"
                else:
                    salary = "Competitive"

                jobs.append({
                    "id": job_id,
                    "title": j.get("job_title", ""),
                    "company": company,
                    "location": location,
                    "type": "Remote" if j.get("job_is_remote") else "On-site",
                    "salary": salary,
                    "posted": j.get("job_posted_at_datetime_utc","")[:10],
                    "description": (j.get("job_description","")[:250] + "...") if j.get("job_description") else "",
                    "requirements": j.get("job_required_skills") or ["Python","Communication"],
                    "applyEmail": apply_email,
                    "applyLink": apply_link,
                })
                job_id += 1
        for j in jobs:
            reqs = j.get("requirements") or []
            if isinstance(reqs, str):
                reqs = [r.strip() for r in reqs.split(",")]
            j["requirements"] = [r for r in reqs if r and isinstance(r, str)][:5] or ["Python", "Communication"]
        return jsonify({"jobs": jobs})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/generate", methods=["POST"])
def generate():
    try:
        job  = request.json["job"]
        reqs = job.get("requirements", [])
        if isinstance(reqs, str):
            reqs = [r.strip() for r in reqs.split(",")]

        raw = ai(f"""Write a job application for Zaynab Taha for: {job["title"]} at {job["company"]}.
Candidate: MSc AI (Ottawa), BSc IT (PMU Dhahran), Junior ML Dev at Optvance (gas lift ML pipeline),
AI Developer at DTH Technology (full-stack AI farm OS, 4 USPTO patents), IT intern at Honeywell Dhahran.
Skills: Python, scikit-learn, pandas, SQL, PostgreSQL, JavaScript, REST APIs, Git, Linux, Power BI.
Requirements for this role: {", ".join(reqs)}
Job description: {job.get("description","")}

Return ONLY valid JSON, no markdown, no extra text:
{{"emailSubject":"...","emailBody":"3 professional paragraphs mentioning resume is attached, ending with Zaynab Taha","resumeSummary":"2 sentences about Zaynab tailored to this role - describe her skills relevant to this position, do NOT mention the company name by name","highlightedSkills":["s1","s2","s3","s4"],"fitScore":85,"fitReason":"one sentence"}}""")
        docs = json.loads(raw)
        return jsonify({"docs": docs})
    except Exception as e:
        return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500

@app.route("/api/send", methods=["POST"])
def send():
    try:
        import sys
        print("SEND CALLED", file=sys.stderr)
        job  = request.json["job"]
        docs = request.json["docs"]

        svc, err = gmail()
        if not svc:
            return jsonify({"error": err or "Gmail not connected"}), 401

        company_name = job.get("company", "")
        apply_link   = job.get("applyLink", "")
        found_email  = find_company_email(company_name, apply_link)

        def is_safe_hr_email(email):
            local = email.split("@")[0].lower()
            hr_keywords = ['hr','career','recruit','talent','hiring','jobs','apply','people','work','info','contact','hello','accommodation','candidate','application','team','support']
            if any(k in local for k in hr_keywords): return True
            if '.' in local:
                parts = local.split('.')
                if all(p.isalpha() and len(p) >= 2 for p in parts):
                    return False
            if local.isalpha() and len(local) <= 12:
                return False
            return True

        if not is_safe_hr_email(found_email):
            domain = found_email.split("@")[1]
            found_email = f"careers@{domain}"

        final_email = found_email
        scraped_file = Path("scraped_jobs.json")

        def is_personal_email(email):
            local = email.split("@")[0].lower()
            if local.isalpha() and len(local) <= 15 and len(local) >= 3:
                return True
            if '.' in local:
                parts = local.split('.')
                if len(parts) == 2 and all(p.isalpha() and 2 <= len(p) <= 15 for p in parts):
                    return True
            return False

        KNOWN_INVALID = ["careers@stripe.com","careers@deepmind.com","careers@anthropic.com","careers@google.com","careers@meta.com","careers@apple.com","careers@microsoft.com","careers@amazon.com"]
        is_guessed = final_email in KNOWN_INVALID or is_personal_email(final_email)
        if scraped_file.exists():
            try:
                scraped = json.loads(scraped_file.read_text())
                for sj in scraped:
                    if (sj.get("title","").lower() == job.get("title","").lower() and
                        sj.get("company","").lower() == job.get("company","").lower()):
                        scraped_email = sj.get("applyEmail","")
                        if scraped_email and not any(scraped_email.startswith(p) for p in ["careers@","jobs@","hr@","hiring@","recruit@"]):
                            final_email = scraped_email
                            is_guessed = False
                        break
            except: pass

        if is_guessed:
            return jsonify({"error": f"Cannot send — no verified email found for {company_name}."}), 400

        job["applyEmail"] = final_email

        fit_score = docs.get("fitScore", 0)
        if fit_score < 70:
            return jsonify({"error": f"Match score {fit_score}% is below minimum 70%."}), 400

        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import mm
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_CENTER
        from io import BytesIO

        summary = docs.get("resumeSummary", "Experienced junior AI/ML developer.")
        job_title_clean = re.sub(r"[^a-zA-Z0-9]","_", job["title"])
        resume_name = f"Zaynab_Taha_Resume_{job_title_clean}.pdf"

        buf = BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18*mm, rightMargin=18*mm, topMargin=14*mm, bottomMargin=14*mm)
        s = getSampleStyleSheet()
        name_style    = ParagraphStyle("name",    fontSize=22, fontName="Helvetica-Bold", alignment=TA_CENTER, spaceAfter=0, spaceBefore=0, textColor=colors.HexColor("#1a1a1a"), leading=28)
        sub_style     = ParagraphStyle("sub",     fontSize=10, fontName="Helvetica",      alignment=TA_CENTER, spaceAfter=4, spaceBefore=0, textColor=colors.HexColor("#444444"), leading=14)
        contact_style = ParagraphStyle("contact", fontSize=8,  fontName="Helvetica",      alignment=TA_CENTER, spaceAfter=6, textColor=colors.HexColor("#666666"))
        section_style = ParagraphStyle("section", fontSize=9,  fontName="Helvetica-Bold", spaceBefore=8, spaceAfter=3, textColor=colors.HexColor("#1a1a1a"))
        summary_style2 = ParagraphStyle("sum2",   fontSize=10, fontName="Helvetica-Oblique", backColor=colors.HexColor("#f5fdf7"), borderPadding=6, leading=15, leftIndent=6, rightIndent=6, spaceAfter=4, textColor=colors.HexColor("#1a3a1a"))
        role_style    = ParagraphStyle("role",    fontSize=10, fontName="Helvetica-Bold",  spaceAfter=1)
        bullet_style  = ParagraphStyle("bullet",  fontSize=9.5,fontName="Helvetica", spaceAfter=2, leftIndent=14, firstLineIndent=-10, leading=14)
        skill_style   = ParagraphStyle("skill",   fontSize=9,  fontName="Helvetica", spaceAfter=2, leading=13)
        cert_style    = ParagraphStyle("cert",    fontSize=9,  fontName="Helvetica", spaceAfter=1, leftIndent=12, firstLineIndent=-8)

        def section(title):
            return [Spacer(1, 4*mm), Paragraph(title.upper(), section_style), HRFlowable(width="100%", thickness=1, color=colors.HexColor("#2d7a45"), spaceAfter=4)]

        def bullet(text):
            return Paragraph(f"&#8211; {text}", bullet_style)

        def exp_entry(role, company, period, bullets):
            items = [Paragraph(f"<b>{role}</b>  <font size=9 color='#666666'>| {company} | {period}</font>", role_style)]
            for b in bullets:
                items.append(bullet(b))
            items.append(Spacer(1, 2*mm))
            return items

        story = []
        story.append(Spacer(1, 4*mm))
        story.append(Paragraph("Zaynab Taha", name_style))
        story.append(Spacer(1, 2*mm))
        story.append(Paragraph("Junior AI/ML Developer &nbsp;&bull;&nbsp; Data Analyst &nbsp;&bull;&nbsp; MSc Artificial Intelligence Candidate", sub_style))
        story.append(Spacer(1, 1*mm))
        story.append(Paragraph("Dhahran, Saudi Arabia &nbsp;&bull;&nbsp; Canadian Citizen &nbsp;&bull;&nbsp; zay.taha@gmail.com &nbsp;&bull;&nbsp; linkedin.com/in/zaynab-taha &nbsp;&bull;&nbsp; IELTS 7.0", contact_style))
        story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1a1a1a"), spaceAfter=6))
        story += section("Professional Summary")
        story.append(Paragraph(summary, summary_style2))
        story += section("Education")
        story += exp_entry("MSc Interdisciplinary Artificial Intelligence", "University of Ottawa, Canada", "2025-Present", ["Part-time Online | Foundations of Machine Learning, System Optimization"])
        story += exp_entry("BSc Information Technology", "Prince Mohammed Bin Fahd University, Dhahran", "2021-2025", ["Database Systems, Business Intelligence, Network Security, Cloud Computing, Software Engineering, ERP Systems"])
        story += section("Technical Experience")
        story += exp_entry("Junior AI/ML Developer", "Optvance", "2024-Present", ["Built ML pipeline for gas lift optimization in oil & gas using Python and supervised learning", "Wrote data preprocessing scripts to clean and structure production sensor data", "Contributed to deployment documentation and testing across multiple client projects"])
        story += exp_entry("AI Developer & Co-Inventor", "DTH Technology SARL", "2023-Present", ["Co-invented 4 USPTO patent applications in agricultural tech, energy, and industrial safety", "Built full-stack AI farm OS with PostgreSQL, voice NLP, WhatsApp parsing, and Claude AI API", "Designed and deployed company technology portfolio website (HTML/CSS/JavaScript)"])
        story += exp_entry("IT Support Intern", "Honeywell", "Summer 2024", ["Reimaged and configured enterprise workstations with OS installation and software deployment", "Diagnosed and resolved technical issues for 10+ employees daily", "Documented IT procedures and participated in cross-functional operations meetings"])
        story += section("Technical Skills")
        for cat, val in [
            ("Languages", "Python, Java, SQL, HTML, CSS, JavaScript"),
            ("ML &amp; Data", "scikit-learn, pandas, NumPy, supervised learning, data cleaning, feature engineering"),
            ("Databases", "PostgreSQL, SQLite, Supabase, database schema design"),
            ("Cloud &amp; Systems", "Cloud architecture (IaaS/PaaS/SaaS), OS administration, Linux/Ubuntu"),
            ("Web &amp; Networking", "REST APIs, web development, network security, firewall configuration"),
            ("Tools", "Git/GitHub, Power BI, Microsoft 365, ERP systems, IBM SPSS Modeler"),
        ]:
            story.append(Paragraph(f"<b>{cat}:</b> {val}", skill_style))
        story += section("Certifications")
        for cert in ["Supervised Learning with scikit-learn — DataCamp (2025)", "Generative AI Engineering — IBM (2025)", "AI for Everyone — DeepLearning.AI (2025)", "Cybersecurity Threat Vectors — Microsoft (2025)", "Healthcare IT Support — Johns Hopkins University (2025)", "Blockchain Foundations — Coursera/ConsenSys (2024)"]:
            story.append(Paragraph(f"&#8211; {cert}", cert_style))
        story += section("Intellectual Property")
        story.append(bullet("Co-inventor on 4 USPTO patent applications (pending) in agricultural technology, renewable energy, and industrial safety — filed 2023-2024 under DTH Technology SARL"))
        doc.build(story)
        resume_bytes = buf.getvalue()

        body_text = docs.get("emailBody", "")
        paras     = [p.strip() for p in body_text.split("\n\n") if p.strip()]
        html_body = ('<div style="font-family:Arial,sans-serif;font-size:14px;color:#1a1a1a;max-width:600px;line-height:1.7;padding:20px">'
            + "".join(f'<p style="margin:0 0 16px">{p}</p>' for p in paras)
            + '<hr style="border:none;border-top:1px solid #eee;margin:24px 0"/>'
            + '<p style="font-size:11px;color:#999">zay.taha@gmail.com &nbsp;&middot;&nbsp; linkedin.com/in/zaynab-taha &nbsp;&middot;&nbsp; Resume attached</p>'
            + "</div>")

        msg = MIMEMultipart("mixed")
        msg["From"]    = SENDER
        msg["To"]      = job["applyEmail"]
        msg["Subject"] = docs["emailSubject"]
        alt = MIMEMultipart("alternative")
        alt.attach(MIMEText(body_text, "plain"))
        alt.attach(MIMEText(html_body, "html"))
        msg.attach(alt)
        att = MIMEBase("application", "pdf")
        att.set_payload(resume_bytes)
        encoders.encode_base64(att)
        att.add_header("Content-Disposition", f'attachment; filename="{resume_name}"')
        msg.attach(att)
        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        svc.users().messages().send(userId="me", body={"raw": raw}).execute()

        import datetime
        job_key = f"{job.get('title','')}|{job.get('company','')}".lower()
        app_record = {"id": int(datetime.datetime.now().timestamp() * 1000), "jobKey": job_key, "title": job.get("title",""), "company": job.get("company",""), "email": final_email, "subject": docs.get("emailSubject",""), "status": "Applied", "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "fitScore": docs.get("fitScore", 0)}
        apps = load_applied()
        if not any(a.get("jobKey") == job_key for a in apps):
            apps.insert(0, app_record)
            save_applied(apps)
        return jsonify({"success": True, "jobKey": job_key})
    except Exception as e:
        return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500

@app.route("/api/inbox")
def inbox():
    try:
        svc, err = gmail()
        if not svc:
            return jsonify({"error": err}), 401
        results = svc.users().messages().list(userId="me", q="job OR application OR hiring OR recruiter OR interview", maxResults=10).execute()
        emails = []
        for m in results.get("messages", []):
            msg = svc.users().messages().get(userId="me", id=m["id"], format="metadata", metadataHeaders=["From","Subject","Date"]).execute()
            h   = {x["name"]: x["value"] for x in msg["payload"]["headers"]}
            emails.append({"id":m["id"],"from":h.get("From",""),"subject":h.get("Subject",""),"preview":msg.get("snippet","")[:120],"date":h.get("Date","")})
        return jsonify({"emails": emails})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

APPLIED_FILE = Path("applied_jobs.json")

def load_applied():
    if APPLIED_FILE.exists():
        return json.loads(APPLIED_FILE.read_text())
    return []

def save_applied(apps):
    APPLIED_FILE.write_text(json.dumps(apps, indent=2))

@app.route("/api/applications", methods=["GET"])
def get_applications():
    return jsonify({"applications": load_applied()})

@app.route("/api/applications", methods=["POST"])
def add_application():
    app_data = request.json
    apps = load_applied()
    apps.insert(0, app_data)
    save_applied(apps)
    return jsonify({"success": True})

@app.route("/api/applications/<int:app_id>", methods=["PATCH"])
def update_application(app_id):
    apps = load_applied()
    for a in apps:
        if a.get("id") == app_id:
            a.update(request.json)
            break
    save_applied(apps)
    return jsonify({"success": True})

@app.route("/api/applied-ids", methods=["GET"])
def get_applied_ids():
    apps = load_applied()
    ids = [a.get("jobKey") for a in apps if a.get("jobKey")]
    return jsonify({"ids": ids})

@app.route("/api/bulk-send", methods=["POST"])
def bulk_send():
    try:
        svc, err = gmail()
        if not svc:
            return jsonify({"error": err}), 401
        data       = request.json
        emails     = data.get("emails", [])
        job_title  = data.get("jobTitle", "")
        company    = data.get("company", "")
        resume_b64 = data.get("resumePdf", "")
        custom_msg = data.get("customMessage","")
        if not emails:
            return jsonify({"error": "No emails provided"}), 400
        if not resume_b64:
            return jsonify({"error": "No resume uploaded"}), 400
        prompt = f"""You are writing a job application email for Zaynab Taha.
Zaynab Taha — Junior AI/ML Developer & Data Analyst
- BSc Information Technology, Prince Mohammed bin Fahd University (GPA 3.3)
- MSc Artificial Intelligence, University of Ottawa (in progress)
- Experience: AI & Data Analyst at Optvance.ai, AI Developer at DTH Technology, IT Support intern at Honeywell
- Skills: Python, SQL, scikit-learn, pandas, Azure ML, Power BI, JavaScript, Git
- Co-inventor on 4 USPTO patent applications in AI
- Canadian citizen, based in Saudi Arabia, open to remote/Canada/Saudi/Bahrain/UAE
- Email: zay.taha@gmail.com | LinkedIn: linkedin.com/in/zaynab-taha
Job context: {f'Applying for {job_title} at {company}' if job_title else 'General application for data analyst / junior AI developer roles'}
{f'Custom note to include: {custom_msg}' if custom_msg else ''}
Write a professional, concise job application email (3 short paragraphs).
Return ONLY valid JSON: {{"subject": "email subject line", "body": "full email body text"}}"""
        raw_ai = ai(prompt)
        docs = json.loads(raw_ai)
        subject = docs.get("subject", f"Application - {job_title or 'Data Analyst / Junior AI Developer'}")
        body    = docs.get("body", "")
        resume_bytes = base64.b64decode(resume_b64)
        if data.get('previewOnly'):
            return jsonify({'success': True, 'subject': subject, 'body': body})
        results = []
        for email_addr in emails:
            email_addr = email_addr.strip()
            if not email_addr or "@" not in email_addr:
                results.append({"email": email_addr, "status": "skipped", "reason": "invalid"})
                continue
            try:
                msg = MIMEMultipart()
                msg["From"]    = SENDER
                msg["To"]      = email_addr
                msg["Subject"] = subject
                msg.attach(MIMEText(body, "plain"))
                part = MIMEBase("application", "octet-stream")
                part.set_payload(resume_bytes)
                encoders.encode_base64(part)
                part.add_header("Content-Disposition", 'attachment; filename="Zaynab_Taha_Resume.pdf"')
                msg.attach(part)
                raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
                svc.users().messages().send(userId="me", body={"raw": raw}).execute()
                results.append({"email": email_addr, "status": "sent"})
                time.sleep(0.5)
            except Exception as e:
                results.append({"email": email_addr, "status": "failed", "reason": str(e)})
        sent_count = sum(1 for r in results if r["status"] == "sent")
        return jsonify({"success": True, "sent": sent_count, "total": len(emails), "subject": subject, "results": results})
    except Exception as e:
        return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500

if __name__ == "__main__":
    print("\n⚡ JobAgent AI")
    print(f"   Sender : {SENDER}")
    print("   Open   : http://localhost:5000\n")
    app.run(debug=False, port=5000)
