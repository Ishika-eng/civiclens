# CivicLens — Submission Pack

Everything you need to complete the five submission items.

---

## ✅ Submission checklist

| Item | Status | Action |
|---|---|---|
| **Brief description** | ✅ ready | Copy the block below |
| **GitHub repository** | ⏳ push needed | Run "Push to GitHub" commands |
| **Deployment link** | ⏳ deploy needed | Run "Deploy to Cloud Run" commands |
| **Final PPT** | ✅ generated | `CivicLens_Pitch.pptx` |
| **Demo video (≤3 min)** | ⏳ record | Follow the storyboard |

---

## 1. Brief description (paste into the form)

> **CivicLens** is an AI-powered decision intelligence platform that helps citizens,
> communities, and city stakeholders turn raw civic data into decisions. Users ask
> questions in plain language and get instant answers with charts and the underlying
> query shown for transparency. It grounds policy answers in real documents with
> citations (RAG), proactively detects anomalies like complaint spikes and air-quality
> breaches, forecasts the next 7 days with confidence bands, generates ranked
> evidence-backed recommendations, and closes the loop with one-click automated
> dispatch and notifications. Built on the Google Cloud ecosystem — Gemini for
> natural-language understanding and text-to-SQL, deployed on Cloud Run, and designed
> to scale to BigQuery, BigQuery ML, Vertex AI Search, and the Agent Development Kit.
> It runs fully offline in a deterministic demo mode and upgrades to live Gemini with
> a single API key.

---

## 2. Push to GitHub

```bash
# create an empty repo on github.com first (no README), then:
cd civiclens
gh repo create civiclens --public --source=. --push        # if you have gh CLI
# — or manually —
git remote add origin https://github.com/<you>/civiclens.git
git branch -M main
git push -u origin main
```

## 3. Deploy to Cloud Run (public URL)

Prereqs: a Google Cloud project with billing, `gcloud` installed & authenticated.

```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
gcloud services enable run.googleapis.com cloudbuild.googleapis.com

cd civiclens
gcloud run deploy civiclens \
  --source . \
  --region asia-south1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_MODEL=gemini-2.5-flash
  # add ,GEMINI_API_KEY=YOUR_KEY to enable live Gemini
```

The command prints a `https://civiclens-xxxxx.a.run.app` URL — that is your
**deployment link**. (No GCP? The same Dockerfile deploys to Render, Railway, or
Fly.io — any container host.)

Get a free Gemini key at https://aistudio.google.com/apikey.

---

## 4. Demo video storyboard (target 2:45)

| Time | Scene | Say |
|---|---|---|
| 0:00–0:20 | Title slide → dashboard KPIs | "Communities drown in data but starve for decisions. CivicLens closes the gap from question to action." |
| 0:20–0:55 | **Ask** tab, click a chip | "Ask in plain English — which wards have the most complaints? It writes the SQL, answers, and charts it. Notice the query is shown — fully explainable." |
| 0:55–1:15 | Ask a policy question | "Ask a policy question and it answers from real documents with citations — grounded, not hallucinated." |
| 1:15–1:45 | **Insights** tab | "Without being asked, it flags anomalies — a 133% complaint spike in the Market District and an air-quality breach in Industrial East." |
| 1:45–2:10 | **Forecast** tab | "It forecasts the next 7 days with a confidence band, so teams act before problems escalate." |
| 2:10–2:40 | **Decide & Act** → Dispatch | "It turns insight into ranked recommendations with evidence, and one click dispatches the action and notifies the team — the loop is closed." |
| 2:40–2:55 | Architecture slide | "Built on Google Cloud — Gemini, Cloud Run, BigQuery, ADK. Thank you." |

**Recording tips:** run locally at `http://localhost:8080` (or your Cloud Run URL),
use QuickTime / Loom / OBS screen recording, keep it under 3:00. Enable a Gemini key
before recording so answers look dynamic.

---

## 5. PPT
`CivicLens_Pitch.pptx` in this folder — 10 slides matching the standard hackathon
template (Problem, Solution, Features, Architecture, Tech, Impact, Roadmap).
