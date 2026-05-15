"""
JobAgent Scraper — Zaynab Taha
Sources: We Work Remotely (RSS), Greenhouse boards, LinkedIn (apply link only)
Only shows: Data Analyst, Data Scientist, IT Support, Python Dev, AI/ML Engineer, Junior roles
Locations: Remote, Saudi Arabia, Canada, Bahrain, UAE only
"""

import json, re, time, requests
from pathlib import Path
from bs4 import BeautifulSoup
from collections import Counter

SESSION = requests.Session()
SESSION.headers.update({
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'text/html,application/xhtml+xml,*/*;q=0.8',
})

# ── FILTER RULES ──────────────────────────────────────────────────────────────

EXCLUDE = [
    'senior','sr.','sr ','staff','principal','director','vp ','head of',
    'lead ','manager','architect','cto','ciso','chief','counsel','lawyer',
    '5+ year','6+ year','7+ year','8+ year','9+ year','10+ year',
    'devops','devsecops','sre ','site reliability','platform engineer',
    'infrastructure engineer','security engineer','network engineer',
    'go core','mobile platform','solutions engineer','partner engineer',
    'billing analyst','order management','ar analyst','general counsel',
    'implementation engineer','developer relations','developer productivity',
    'sales','marketing','legal','finance','accounting','fraud','kyc','aml',
    'customer success','front desk','procurement','real estate','recruiter',
    'physical security','data center','safeguards','enforcement',
]

RELEVANT = [
    'data analyst','data scientist','data engineer',
    'business analyst','business intelligence',
    'ai engineer','ml engineer','machine learning engineer',
    'it support','it technician','helpdesk','it specialist',
    'python developer','python engineer',
    'junior software engineer','junior developer','junior engineer',
    'junior analyst','junior data','entry level data','associate data',
    'associate analyst','analytics engineer',
    'ai developer','ai specialist','ai researcher',
    'software engineer, data','software engineer, ai','software engineer, ml',
]

ALLOWED_LOCATIONS = [
    'remote','saudi','riyadh','jeddah','dhahran','ksa',
    'canada','ottawa','toronto','vancouver','montreal',
    'bahrain','manama','uae','dubai','abu dhabi',
]

BAD_EMAIL_DOMAINS = [
    'example.com','sentry.io','w3.org','schema.org','google.com',
    'facebook.com','twitter.com','linkedin.com','github.com',
    'cloudflare.com','amazonaws.com','apple.com','microsoft.com',
]

FAKE_COMPANIES = [
    'synergisticit','synergistic it','sundayy','bebee',
    'jobright','theirstack','clearancejobs',
]

def job_fits(title):
    tl = title.lower()
    if any(k in tl for k in EXCLUDE): return False
    if any(k in tl for k in RELEVANT): return True
    return False

def location_ok(location, job_type=''):
    loc = (location + ' ' + job_type).lower()
    return any(l in loc for l in ALLOWED_LOCATIONS)

def is_real_company(company):
    return not any(f in company.lower() for f in FAKE_COMPANIES)

def extract_emails(text):
    raw = re.findall(r'\b[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,6}\b', text)
    return [e for e in set(raw)
            if not any(b in e.lower() for b in BAD_EMAIL_DOMAINS)
            and len(e) < 60
            and re.match(r'^[a-zA-Z]{2,6}$', e.split('.')[-1])]

def is_personal_email(email):
    local = email.split('@')[0].lower()
    if local.isalpha() and 3 <= len(local) <= 15: return True
    if '.' in local:
        parts = local.split('.')
        if len(parts) == 2 and all(p.isalpha() and 2 <= len(p) <= 15 for p in parts):
            return True
    return False

def best_email(emails):
    good = [e for e in emails if not is_personal_email(e)]
    hr = [e for e in good if any(k in e.lower() for k in
          ['hr','career','recruit','talent','hiring','jobs','apply','people',
           'work','hello','info','contact','team','accommodations','candidate'])]
    return hr[0] if hr else (good[0] if good else None)

# ── SOURCE 1: WE WORK REMOTELY ────────────────────────────────────────────────

def scrape_weworkremotely():
    print('  → We Work Remotely...')
    jobs = []
    feeds = [
        'https://weworkremotely.com/categories/remote-programming-jobs.rss',
        'https://weworkremotely.com/categories/remote-data-science-jobs.rss',
        'https://weworkremotely.com/categories/remote-devops-sysadmin-jobs.rss',
    ]
    for feed in feeds:
        try:
            r = SESSION.get(feed, timeout=15)
            if r.status_code != 200: continue
            soup = BeautifulSoup(r.text, 'xml')
            items = soup.find_all('item')[:30]

            # Find site-wide emails (appear in 2+ listings = not job-specific)
            all_emails = []
            for item in items:
                desc = item.find('description')
                text = BeautifulSoup(desc.text if desc else '', 'html.parser').get_text()
                all_emails.extend(extract_emails(text))
            site_wide = {e for e, c in Counter(all_emails).items() if c >= 2}

            for item in items:
                title_raw = item.find('title')
                if not title_raw: continue
                title_text = title_raw.text.strip()

                # WWR format: "Company: Job Title"
                if ':' in title_text:
                    company, title = title_text.split(':', 1)
                    company = company.strip()
                    title = title.strip()
                else:
                    continue

                if not job_fits(title): continue
                if not is_real_company(company): continue

                desc_el = item.find('description')
                desc_text = BeautifulSoup(desc_el.text if desc_el else '', 'html.parser').get_text()
                emails = [e for e in extract_emails(desc_text)
                          if e not in site_wide and not is_personal_email(e)]
                email = best_email(emails)

                # WWR link is in guid or after link tag
                guid_el = item.find('guid')
                link = guid_el.text.strip() if guid_el else ''
                if not link:
                    # Try to get link from item URL
                    for tag in item.children:
                        if hasattr(tag,'name') and tag.name == 'link' and tag.string:
                            link = tag.string.strip()
                            break

                jobs.append({
                    'title': title, 'company': company,
                    'location': 'Remote', 'type': 'Remote',
                    'salary': 'Competitive', 'posted': 'Recent',
                    'description': desc_text[:300], 'tags': [],
                    'applyEmail': email, 'applyLink': link,
                    'source': 'weworkremotely',
                })
        except Exception as e:
            print(f'    Error: {e}')
    print(f'    {len(jobs)} matching jobs')
    return jobs

# ── SOURCE 2: REMOTIVE ───────────────────────────────────────────────────────

def scrape_remotive():
    print('  → Remotive...')
    jobs = []
    categories = ['data','software-dev','devops-sysadmin']
    RELEVANT_CHECK = [
        'data analyst','data scientist','junior','entry level','associate',
        'it support','python developer','ai engineer','ml engineer',
        'machine learning','analytics engineer','business analyst',
    ]
    EXCLUDE_CHECK = [
        'senior','sr.','staff','principal','director','lead ','manager',
        'devops','infrastructure','security engineer','solutions engineer',
        'partner engineer','platform engineer','go core','developer relations',
    ]
    for cat in categories:
        try:
            r = SESSION.get(f'https://remotive.com/api/remote-jobs?category={cat}&limit=50',
                           timeout=15)
            if r.status_code != 200: continue
            for j in r.json().get('jobs', []):
                title = j.get('title','').strip()
                tl = title.lower()
                if any(k in tl for k in EXCLUDE_CHECK): continue
                if not any(k in tl for k in RELEVANT_CHECK): continue
                company = j.get('company_name','')
                if not is_real_company(company): continue
                desc = j.get('description','')
                from bs4 import BeautifulSoup as BS
                desc_text = BS(desc, 'html.parser').get_text()[:300]
                emails = [e for e in extract_emails(desc_text) if not is_personal_email(e)]
                email = best_email(emails)
                jobs.append({
                    'title': title, 'company': company,
                    'location': j.get('candidate_required_location','Remote'),
                    'type': 'Remote',
                    'salary': j.get('salary','Competitive') or 'Competitive',
                    'posted': j.get('publication_date','')[:10],
                    'description': desc_text, 'tags': j.get('tags',[]),
                    'applyEmail': email,
                    'applyLink': j.get('url',''),
                    'source': 'remotive',
                })
        except Exception as e:
            print(f'    Remotive error: {e}')
    print(f'    {len(jobs)} matching jobs')
    return jobs

# ── SOURCE 3: JOBICY ──────────────────────────────────────────────────────────

def scrape_jobicy():
    print('  → Jobicy...')
    jobs = []
    tags = ['data-analyst','machine-learning','python','it-support','junior-developer']
    RELEVANT_CHECK = [
        'data analyst','data scientist','junior','entry level','associate',
        'it support','python','ai engineer','ml engineer','machine learning',
        'analytics','business analyst',
    ]
    EXCLUDE_CHECK = [
        'senior','sr.','staff','principal','director','lead ','manager',
        'devops','security engineer','solutions engineer','platform engineer',
    ]
    seen = set()
    for tag in tags:
        try:
            r = SESSION.get(f'https://jobicy.com/api/v2/remote-jobs?count=20&tag={tag}',
                           timeout=15)
            if r.status_code != 200: continue
            for j in r.json().get('jobs', []):
                title = j.get('jobTitle','').strip()
                tl = title.lower()
                if any(k in tl for k in EXCLUDE_CHECK): continue
                if not any(k in tl for k in RELEVANT_CHECK): continue
                company = j.get('companyName','')
                if not is_real_company(company): continue
                key = f"{title}|{company}".lower()
                if key in seen: continue
                seen.add(key)
                desc_text = j.get('jobExcerpt','')[:300]
                jobs.append({
                    'title': title, 'company': company,
                    'location': j.get('jobGeo','Remote') or 'Remote',
                    'type': 'Remote',
                    'salary': j.get('annualSalaryMin','') or 'Competitive',
                    'posted': j.get('pubDate','')[:10],
                    'description': desc_text, 'tags': [],
                    'applyEmail': None,
                    'applyLink': j.get('url',''),
                    'source': 'jobicy',
                })
        except Exception as e:
            print(f'    Jobicy error: {e}')
    print(f'    {len(jobs)} matching jobs')
    return jobs

# ── SOURCE 4: GREENHOUSE ──────────────────────────────────────────────────────


def scrape_greenhouse():
    print('  → Greenhouse...')
    jobs = []
    companies = [
        # Data/analytics companies
        ('dbt-labs','dbt Labs'), ('metabase','Metabase'),
        ('hex','Hex Technologies'), ('preset','Preset'),
        # Canada companies with junior programs  
        ('shopify','Shopify'), ('wealthsimple','Wealthsimple'),
        ('hootsuite','Hootsuite'), ('lightspeed','Lightspeed'),
        ('benchsci','BenchSci'), ('1password','1Password'),
        # Remote-first
        ('zapier','Zapier'), ('notion','Notion'),
        ('airtable','Airtable'), ('loom','Loom'),
        ('miro','Miro'), ('typeform','Typeform'),
        # AI/ML companies
        ('huggingface','Hugging Face'), ('cohere','Cohere'),
        ('scale-ai','Scale AI'), ('labelbox','Labelbox'),
        # Gulf tech
        ('careem','Careem'), ('noon','Noon'), ('unifonic','Unifonic'),
        # Others
        ('fivetran','Fivetran'), ('linear','Linear'),
    ]
    for slug, name in companies:
        try:
            r = SESSION.get(
                f'https://boards.greenhouse.io/v1/boards/{slug}/jobs?content=true',
                timeout=10)
            if r.status_code != 200: continue
            for j in r.json().get('jobs', []):
                title = j.get('title','').strip()
                if not job_fits(title): continue
                loc = j.get('location',{}).get('name','Remote')
                jtype = 'Remote' if 'remote' in loc.lower() else 'On-site'
                if not location_ok(loc, jtype): continue
                content_html = j.get('content','')
                content_text = BeautifulSoup(content_html, 'html.parser').get_text()
                emails = [e for e in extract_emails(content_text) if not is_personal_email(e)]
                email = best_email(emails)
                jobs.append({
                    'title': title, 'company': name,
                    'location': loc, 'type': jtype,
                    'salary': 'Competitive',
                    'posted': j.get('updated_at','')[:10],
                    'description': content_text[:300], 'tags': [],
                    'applyEmail': email,
                    'applyLink': j.get('absolute_url',''),
                    'source': 'greenhouse',
                })
            time.sleep(0.2)
        except: pass
    print(f'    {len(jobs)} matching jobs')
    return jobs

# ── SOURCE 3: LINKEDIN (apply link only) ─────────────────────────────────────

def scrape_linkedin():
    print('  → LinkedIn (apply links only, no email scraping)...')
    jobs = []
    try:
        from playwright.sync_api import sync_playwright
        profile = str(Path.home() / 'AppData/Local/ms-playwright/jobagent-profile')
        queries = [
            ('entry level data analyst', 'remote'),
            ('junior data analyst', 'Saudi Arabia'),
            ('junior data analyst', 'Canada'),
            ('junior AI engineer', 'remote'),
            ('IT support specialist', 'Saudi Arabia'),
            ('junior python developer', 'remote'),
            ('data analyst', 'Bahrain'),
        ]
        with sync_playwright() as p:
            ctx = p.chromium.launch_persistent_context(
                profile, headless=False, slow_mo=50,
                args=['--disable-blink-features=AutomationControlled'],
                ignore_default_args=['--enable-automation'],
            )
            page = ctx.new_page()
            for query, location in queries:
                try:
                    q = query.replace(' ','%20')
                    l = location.replace(' ','%20')
                    url = (f'https://www.linkedin.com/jobs/search/?keywords={q}'
                           f'&location={l}&f_TPR=r2592000&f_E=1%2C2&sortBy=DD')
                    page.goto(url, wait_until='domcontentloaded', timeout=20000)
                    page.wait_for_timeout(3000)
                    for _ in range(2):
                        page.keyboard.press('End')
                        page.wait_for_timeout(1000)
                    cards = page.query_selector_all(
                        '.job-card-container, .base-card, .job-search-card')
                    count = 0
                    for card in cards[:12]:
                        try:
                            t = card.query_selector(
                                '.job-card-list__title, .base-search-card__title, h3')
                            c = card.query_selector(
                                '.job-card-container__primary-description, '
                                '.base-search-card__subtitle, h4')
                            lo = card.query_selector(
                                '.job-card-container__metadata-item, '
                                '.job-search-card__location')
                            a = card.query_selector('a')
                            title   = t.inner_text().strip() if t else ''
                            company = c.inner_text().strip() if c else ''
                            loc     = lo.inner_text().strip() if lo else location
                            link    = a.get_attribute('href') if a else ''
                            if not title or not company: continue
                            if not job_fits(title): continue
                            if not is_real_company(company): continue
                            if link and not link.startswith('http'):
                                link = 'https://www.linkedin.com' + link
                            jobs.append({
                                'title': title, 'company': company,
                                'location': loc,
                                'type': 'Remote' if 'remote' in loc.lower() else 'On-site',
                                'salary': 'Competitive', 'posted': 'Recent',
                                'description': f'{title} at {company}', 'tags': [],
                                'applyEmail': None, 'applyLink': link,
                                'source': 'linkedin',
                            })
                            count += 1
                        except: pass
                    print(f"    '{query}' in {location}: {count} jobs")
                    time.sleep(2)
                except Exception as e:
                    print(f"    '{query}': {str(e)[:50]}")
            ctx.close()
    except Exception as e:
        print(f'    LinkedIn error: {e}')
    print(f'    {len(jobs)} total from LinkedIn')
    return jobs

# ── DEDUPLICATE & RANK ────────────────────────────────────────────────────────

FIT_SCORE = {
    'data analyst':15, 'data scientist':15, 'junior data':15,
    'entry level data':15, 'associate data':15,
    'machine learning':12, 'ai engineer':12, 'ml engineer':12,
    'it support':12, 'helpdesk':10, 'it technician':10,
    'python developer':12, 'python engineer':12,
    'junior':8, 'entry':8, 'associate':7, 'intern':6, 'graduate':7,
    'python':5, 'data':4, 'ai':4, 'sql':4, 'analytics':5,
}

LOC_BONUS = {
    'saudi':15, 'dhahran':15, 'riyadh':15, 'jeddah':15, 'ksa':15,
    'bahrain':15, 'manama':15,
    'canada':10, 'ottawa':10, 'toronto':10, 'vancouver':10,
    'uae':8, 'dubai':8,
    'remote':10,
}

def score(job):
    text = (job['title'] + ' ' + job.get('description','')).lower()
    s = sum(pts for kw, pts in FIT_SCORE.items() if kw in text)
    loc = (job.get('location','') + ' ' + job.get('type','')).lower()
    s += sum(pts for kw, pts in LOC_BONUS.items() if kw in loc)
    return s

def dedupe_and_rank(jobs):
    seen = set()
    unique = []
    for j in jobs:
        if not j.get('company'): continue
        key = f"{j['title']}|{j['company']}".lower()
        if key in seen: continue
        seen.add(key)
        unique.append(j)
    unique.sort(key=score, reverse=True)
    return unique[:30]

# ── MAIN ──────────────────────────────────────────────────────────────────────

def run():
    print('\n🚀 Starting JobAgent scraper...\n')

    all_jobs = []
    all_jobs += scrape_weworkremotely()
    all_jobs += scrape_remotive()
    all_jobs += scrape_jobicy()
    all_jobs += scrape_greenhouse()
    all_jobs += scrape_linkedin()

    ranked = dedupe_and_rank(all_jobs)
    print(f'\n📊 Total after dedup + rank: {len(ranked)} jobs\n')

    # Load already-applied keys
    applied_keys = set()
    ap = Path('applied_jobs.json')
    if ap.exists():
        try:
            applied_keys = {a.get('jobKey','') for a in json.loads(ap.read_text())}
        except: pass

    # Filter out already applied
    new_jobs = [j for j in ranked
                if f"{j['title']}|{j['company']}".lower() not in applied_keys]

    print(f'📊 New jobs (excluding already applied): {len(new_jobs)}\n')

    # Assign IDs and save
    results = []
    for i, j in enumerate(new_jobs):
        email = j.get('applyEmail') or ''
        link  = j.get('applyLink') or ''
        print(f"  [{i+1}] {j['title']} @ {j['company']}")
        print(f"       📍 {j['location']}  |  {'✅ '+email if email else '🔗 apply via link'}")
        results.append({
            'id': i+1,
            'title': j['title'],
            'company': j['company'],
            'location': j['location'],
            'type': j['type'],
            'salary': j.get('salary','Competitive'),
            'posted': j.get('posted','Recent'),
            'description': j.get('description',''),
            'requirements': ['Python','Data Analysis','Communication'],
            'applyEmail': email,
            'applyLink': link,
            'source': j.get('source',''),
        })

    with open('scraped_jobs.json', 'w') as f:
        json.dump(results, f, indent=2)

    print(f'\n✅ Saved {len(results)} jobs to scraped_jobs.json')
    print('   Go to http://localhost:5000 and click Find Jobs!\n')

if __name__ == '__main__':
    run()
