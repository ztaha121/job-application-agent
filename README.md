# ⚡ JobAgent AI — Setup Guide

Sends tailored emails with your resume auto-attached via Gmail.

---

## Step 1 — Get a Gmail credentials file

1. Go to https://console.cloud.google.com
2. Create a new project (e.g. "JobAgent")
3. Go to **APIs & Services → Enable APIs** → search and enable **Gmail API**
4. Go to **APIs & Services → Credentials**
5. Click **Create Credentials → OAuth 2.0 Client ID**
6. Application type: **Desktop app** → name it anything → click Create
7. Click **Download JSON** → rename the file to `credentials.json`
8. Place `credentials.json` in this folder (same folder as `app.py`)

---

## Step 2 — Install dependencies

```bash
pip install -r requirements.txt
```

---

## Step 3 — Run the app

```bash
python app.py
```

- First run: a browser window opens asking you to sign in with **zay.taha@gmail.com** and grant permission
- After that, a `token.json` is saved — you won't need to sign in again
- Open **http://localhost:5000** in your browser

---

## Step 4 — Use it

1. Enter your **Anthropic API key** at the top (get one at https://console.anthropic.com)
2. Click **Find Jobs for Zaynab** — the AI searches for matching roles
3. Click **Apply with AI ✨** on any job
4. Review the tailored email and resume summary
5. Click **Send Email + Attach Resume via Gmail**
   - Email is sent from zay.taha@gmail.com
   - Your tailored resume (HTML file) is attached automatically

---

## Files

```
jobagent/
├── app.py              ← Backend server
├── requirements.txt    ← Python dependencies
├── credentials.json    ← YOU ADD THIS (from Google Cloud)
├── token.json          ← Auto-created on first login
└── static/
    └── index.html      ← Frontend UI
```

---

## Notes

- The resume is tailored per job — each one gets a custom 2-sentence summary at the top
- Applications are tracked in the Tracker tab
- Inbox tab reads your real Gmail for job-related replies
- Your API key is saved in your browser's localStorage (never sent anywhere except Anthropic)
