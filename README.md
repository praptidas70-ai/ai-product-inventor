# ⚡ AI Product Inventor

Discover real unmet consumer needs from product reviews and community discussions, then generate data-backed product concepts.

## Quick Start (Local)

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/ai-product-inventor.git
cd ai-product-inventor

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set your Anthropic API key (optional — app works without it using fallback data)
export ANTHROPIC_API_KEY=your_key_here   # Mac/Linux
set ANTHROPIC_API_KEY=your_key_here      # Windows

# 4. Run
streamlit run app.py
```

Open http://localhost:8501 in your browser.

---

## Project Structure

```
ai-product-inventor/
├── app.py                 # Main Streamlit dashboard
├── data.py                # Sample reviews, social posts, pain clusters
├── database.py            # SQLite storage (consumer_insights.db)
├── analysis.py            # Pain point detection engine
├── concept_generator.py   # Claude AI product concept generator
├── requirements.txt
└── README.md
```

---

## Deploy to Streamlit Cloud

1. Push this repo to GitHub (see below)
2. Go to https://share.streamlit.io
3. Click **"New app"**
4. Select your GitHub repo → `app.py`
5. Under **Advanced settings → Secrets**, add:
   ```
   ANTHROPIC_API_KEY = "your_key_here"
   ```
6. Click **Deploy**

---

## Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit — AI Product Inventor"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ai-product-inventor.git
git push -u origin main
```

---

## Features

| Feature | Description |
|---|---|
| 🔥 Pain Points | Clustered consumer complaints with frequency scoring |
| 📋 Evidence Panel | Raw reviews and Reddit posts side-by-side |
| 🎯 Market Gap Detector | DIY workaround signals = missing product categories |
| 💡 Product Concepts | AI-generated concepts with opportunity scoring |
| 📄 Product Brief | Full PM brief: UVP, GTM, pricing, metrics, risks |

---

## Adding Live Data (Production)

Replace the sample data in `data.py` with live scrapers:

- `review_scraper.py` — Playwright scraper for Amazon/Flipkart/Nykaa
- `social_scraper.py` — Reddit API (PRAW) or pushshift for forums

The database schema in `database.py` is already set up for live data ingestion.
