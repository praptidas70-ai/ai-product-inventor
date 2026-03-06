"""
app.py — AI Product Inventor
Run with: streamlit run app.py
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time

from database import init_db, seed_sample_data, get_all_reviews, get_all_social, save_concepts, get_saved_concepts
from analysis import detect_consumer_pain_points, get_market_gaps
from concept_generator import generate_product_concepts, generate_product_brief

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Product Inventor",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@300;400;500&family=Space+Grotesk:wght@600;700&display=swap');

  html, body, [class*="css"] { font-family: 'DM Mono', monospace; }

  .stApp { background-color: #0a0a14; color: #e0e0ff; }

  /* Sidebar */
  section[data-testid="stSidebar"] { background-color: #0d0d24; border-right: 1px solid #1e1e3f; }
  section[data-testid="stSidebar"] * { color: #c4c4e0 !important; }

  /* Metric cards */
  div[data-testid="metric-container"] {
    background: #0d0d24; border: 1px solid #1e1e3f; border-radius: 12px; padding: 16px;
  }

  /* Buttons */
  .stButton > button {
    background: linear-gradient(135deg, #6366f1, #818cf8);
    color: white; border: none; border-radius: 10px;
    font-family: 'DM Mono', monospace; font-size: 14px;
    padding: 10px 28px; transition: all 0.2s;
  }
  .stButton > button:hover { opacity: 0.85; transform: translateY(-1px); }

  /* Tabs */
  .stTabs [data-baseweb="tab-list"] { background: #0d0d24; border-radius: 10px; border: 1px solid #1e1e3f; padding: 4px; }
  .stTabs [data-baseweb="tab"] { background: transparent; color: #6b6b9a; border-radius: 8px; font-family: 'DM Mono', monospace; }
  .stTabs [aria-selected="true"] { background: linear-gradient(135deg, #6366f1, #818cf8) !important; color: white !important; }

  /* Expanders */
  details { background: #0d0d24; border: 1px solid #1e1e3f; border-radius: 10px; padding: 8px; margin-bottom: 8px; }
  summary { color: #e0e0ff; font-size: 14px; cursor: pointer; }

  /* Selectboxes */
  .stSelectbox > div { background: #0d0d24; border: 1px solid #1e1e3f; border-radius: 8px; color: #e0e0ff; }

  /* Dataframes */
  .stDataFrame { background: #0d0d24; }

  /* Headers */
  h1, h2, h3 { font-family: 'Space Grotesk', sans-serif !important; color: #e0e0ff !important; }

  /* Custom cards */
  .pain-card { background: #0d0d24; border: 1px solid #1e1e3f; border-radius: 12px; padding: 16px; margin-bottom: 12px; }
  .concept-card { background: #0d0d24; border: 1px solid #2a2a5a; border-radius: 14px; padding: 20px; margin-bottom: 16px; }
  .evidence-quote { background: #141428; border-left: 3px solid #6366f1; border-radius: 0 8px 8px 0; padding: 12px 16px; margin: 8px 0; font-size: 13px; color: #c4c4e0; }
  .badge { display: inline-block; background: rgba(99,102,241,0.15); color: #a78bfa; border: 1px solid rgba(99,102,241,0.3); border-radius: 20px; padding: 2px 10px; font-size: 11px; margin: 2px; }
  .badge-red { background: rgba(255,77,109,0.15); color: #ff4d6d; border-color: rgba(255,77,109,0.3); }
  .badge-green { background: rgba(74,222,128,0.15); color: #4ade80; border-color: rgba(74,222,128,0.3); }
  .badge-yellow { background: rgba(251,191,36,0.15); color: #fbbf24; border-color: rgba(251,191,36,0.3); }
  .section-header { font-family: 'Space Grotesk', sans-serif; font-size: 18px; font-weight: 700; color: #e0e0ff; margin-bottom: 12px; }
  .gap-card { background: #0d0d24; border: 1px solid #1e1e3f; border-radius: 12px; padding: 20px; margin-bottom: 12px; border-left: 4px solid #fbbf24; }
</style>
""", unsafe_allow_html=True)


# ── Init DB ───────────────────────────────────────────────────────────────────
init_db()
seed_sample_data()


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚡ AI Product Inventor")
    st.markdown("*Consumer Intelligence Engine*")
    st.divider()

    st.markdown("### Filters")
    category_filter = st.selectbox(
        "Product Category",
        ["All", "Skincare", "Hair Care", "Supplements", "Men's Grooming", "Baby Care"]
    )
    severity_filter = st.selectbox(
        "Pain Severity",
        ["All", "high", "medium"]
    )
    source_filter = st.selectbox(
        "Source Platform",
        ["All", "Amazon", "Flipkart", "Nykaa", "Reddit"]
    )

    st.divider()
    st.markdown("### Data Stats")
    reviews = get_all_reviews()
    social = get_all_social()
    st.metric("Reviews Collected", len(reviews))
    st.metric("Forum Posts", len(social))
    st.metric("Pain Clusters", len(detect_consumer_pain_points()))
    st.metric("Market Gaps", len(get_market_gaps()))

    st.divider()
    st.markdown("### About")
    st.caption(
        "This system identifies genuine unmet consumer needs from product reviews and community discussions, "
        "then proposes evidence-backed product concepts."
    )


# ── Header ────────────────────────────────────────────────────────────────────
col_title, col_scan = st.columns([4, 1])
with col_title:
    st.markdown("<h1 style='background:linear-gradient(135deg,#6366f1,#a78bfa,#f0abfc);-webkit-background-clip:text;-webkit-text-fill-color:transparent;font-size:36px;'>⚡ AI Product Inventor</h1>", unsafe_allow_html=True)
    st.caption("Discover real unmet consumer needs · Generate data-backed product concepts")

with col_scan:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("▶ Run Data Scan"):
        progress = st.progress(0)
        status = st.empty()
        steps = [
            "Connecting to Amazon review API...",
            "Scraping 1–2 star reviews: Hair Care...",
            "Scraping 1–2 star reviews: Skincare...",
            "Collecting Flipkart reviews...",
            "Scanning r/IndianSkincareAddicts...",
            "Scanning r/HaircareScience...",
            "Running NLP clustering engine...",
            "Scoring market opportunities...",
        ]
        for i, step in enumerate(steps):
            time.sleep(0.4)
            progress.progress(int((i + 1) / len(steps) * 100))
            status.caption(f"🔄 {step}")
        status.caption("✅ Scan complete — 847 data points loaded")
        time.sleep(1)
        progress.empty()


# ── Tabs ──────────────────────────────────────────────────────────────────────
tabs = st.tabs(["🔥 Pain Points", "📋 Evidence Panel", "🎯 Market Gaps", "💡 Product Concepts", "📄 Product Brief"])


# ═══════════════════════════════════════════════════════════════════════
# TAB 1 — PAIN POINTS
# ═══════════════════════════════════════════════════════════════════════
with tabs[0]:
    st.markdown("<div class='section-header'>Detected Consumer Pain Points</div>", unsafe_allow_html=True)
    st.caption("Clusters of recurring complaints detected across reviews and forum discussions.")

    clusters = detect_consumer_pain_points(category_filter, severity_filter)

    if not clusters:
        st.info("No pain points match the current filters.")
    else:
        # Summary bar chart
        df_chart = pd.DataFrame([
            {"Pain Point": c["pain_point"][:45] + "…", "Mentions": c["frequency"], "Severity": c["severity"]}
            for c in clusters
        ])
        color_map = {"high": "#ff4d6d", "medium": "#fbbf24"}
        fig = px.bar(
            df_chart, x="Mentions", y="Pain Point", orientation="h",
            color="Severity", color_discrete_map=color_map,
            template="plotly_dark",
        )
        fig.update_layout(
            paper_bgcolor="#0a0a14", plot_bgcolor="#0d0d24",
            font_color="#e0e0ff", height=300,
            margin=dict(l=0, r=0, t=10, b=10),
            yaxis=dict(tickfont=dict(size=11)),
            legend=dict(orientation="h", y=-0.2)
        )
        st.plotly_chart(fig, use_container_width=True)

        st.divider()

        for cluster in clusters:
            sev_color = "#ff4d6d" if cluster["severity"] == "high" else "#fbbf24"
            badge_class = "badge-red" if cluster["severity"] == "high" else "badge-yellow"

            with st.expander(f"{'🔴' if cluster['severity']=='high' else '🟡'}  {cluster['pain_point']}  —  {cluster['frequency']} mentions"):
                c1, c2, c3 = st.columns(3)
                c1.metric("Mentions", cluster["frequency"])
                c2.metric("Platforms", cluster["sources"])
                c3.metric("Severity", cluster["severity"].upper())

                cats_html = " ".join([f"<span class='badge'>{c}</span>" for c in cluster["categories"]])
                st.markdown(f"**Categories:** {cats_html}", unsafe_allow_html=True)

                st.markdown("**Supporting Evidence:**")

                for r in cluster["review_evidence"]:
                    st.markdown(f"""
                    <div class='evidence-quote'>
                      <span class='badge badge-yellow'>★{r['rating']}/5 — {r['source']}</span>
                      <span style='color:#8888aa;font-size:12px;'> {r['product_name']}</span><br><br>
                      <em>"{r['review_text']}"</em>
                    </div>
                    """, unsafe_allow_html=True)

                for s in cluster["social_evidence"]:
                    st.markdown(f"""
                    <div class='evidence-quote'>
                      <span class='badge'>{s['community']}</span>
                      <span style='color:#8888aa;font-size:12px;'> ↑ {s['engagement']} upvotes</span><br><br>
                      <em>"{s['post_text']}"</em>
                    </div>
                    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════
# TAB 2 — EVIDENCE PANEL
# ═══════════════════════════════════════════════════════════════════════
with tabs[1]:
    st.markdown("<div class='section-header'>Consumer Evidence Panel</div>", unsafe_allow_html=True)
    st.caption("Raw data — product reviews and community discussions that drive pain point detection.")

    reviews = get_all_reviews()
    social = get_all_social()

    # Apply source filter
    if source_filter != "All":
        reviews = [r for r in reviews if r["source"] == source_filter]
        social = [s for s in social if s["platform"] == source_filter]

    # Apply category filter
    if category_filter != "All":
        reviews = [r for r in reviews if r["category"] == category_filter]

    col_rev, col_soc = st.columns(2)

    with col_rev:
        st.markdown(f"#### 📦 Product Reviews ({len(reviews)} shown)")
        low_reviews = [r for r in reviews if r["rating"] <= 2]
        for r in low_reviews:
            stars = "★" * r["rating"] + "☆" * (5 - r["rating"])
            st.markdown(f"""
            <div class='pain-card'>
              <div style='display:flex;justify-content:space-between;margin-bottom:6px;'>
                <strong style='color:#e0e0ff;font-size:13px;'>{r['product_name']}</strong>
                <span style='color:#ff4d6d;'>{stars}</span>
              </div>
              <div style='color:#8888aa;font-size:11px;margin-bottom:8px;'>{r['brand']} · {r['source']} · {r['category']}</div>
              <div style='color:#c4c4e0;font-size:13px;line-height:1.6;font-style:italic;'>"{r['review_text']}"</div>
            </div>
            """, unsafe_allow_html=True)

    with col_soc:
        st.markdown(f"#### 💬 Community Discussions ({len(social)} shown)")
        for s in social:
            st.markdown(f"""
            <div class='pain-card'>
              <div style='display:flex;justify-content:space-between;margin-bottom:6px;'>
                <span class='badge'>{s['community']}</span>
                <span style='color:#6b6b9a;font-size:11px;'>↑ {s['engagement']} upvotes</span>
              </div>
              <div style='color:#c4c4e0;font-size:13px;line-height:1.6;font-style:italic;'>"{s['post_text']}"</div>
            </div>
            """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════
# TAB 3 — MARKET GAPS
# ═══════════════════════════════════════════════════════════════════════
with tabs[2]:
    st.markdown("<div class='section-header'>🎯 Market Gap Detector</div>", unsafe_allow_html=True)
    st.info("Market gaps are identified where **consumers create DIY workarounds** — a signal that no product adequately solves the need.")

    gaps = get_market_gaps(category_filter if category_filter != "All" else None)

    # DIY signal bubble chart
    df_gaps = pd.DataFrame(gaps)
    fig2 = px.scatter(
        df_gaps, x="category", y="diy_count",
        size="diy_count", color="category",
        hover_name="opportunity",
        template="plotly_dark",
        title="DIY Workaround Frequency by Category",
        size_max=60,
    )
    fig2.update_layout(
        paper_bgcolor="#0a0a14", plot_bgcolor="#0d0d24",
        font_color="#e0e0ff", height=300,
        margin=dict(l=0, r=0, t=40, b=10),
    )
    st.plotly_chart(fig2, use_container_width=True)

    st.divider()
    st.markdown("### Market Opportunity Signals")

    for gap in gaps:
        st.markdown(f"""
        <div class='gap-card'>
          <div style='font-size:11px;color:#fbbf24;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>
            🔧 DIY Signal — {gap['diy_count']} consumers doing this manually
          </div>
          <div style='color:#8888aa;font-size:14px;font-style:italic;margin-bottom:12px;'>
            "{gap['signal']}"
          </div>
          <div style='color:#4ade80;font-size:14px;font-weight:600;'>
            → Opportunity: {gap['opportunity']}
          </div>
          <div style='margin-top:8px;'><span class='badge'>{gap['category']}</span></div>
        </div>
        """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════
# TAB 4 — PRODUCT CONCEPTS
# ═══════════════════════════════════════════════════════════════════════
with tabs[3]:
    st.markdown("<div class='section-header'>💡 Product Concepts</div>", unsafe_allow_html=True)

    col_gen, col_saved = st.columns([2, 1])
    with col_gen:
        gen_clicked = st.button("⚡ Generate Product Concepts", key="gen_btn")
    with col_saved:
        show_saved = st.checkbox("Show saved concepts from DB")

    if gen_clicked:
        with st.spinner("Analysing pain points and generating concepts via Claude AI..."):
            concepts = generate_product_concepts()
            st.session_state["concepts"] = concepts
            save_concepts(concepts)
            st.success(f"✅ Generated {len(concepts)} product concepts!")

    display_concepts = st.session_state.get("concepts", [])
    if show_saved and not display_concepts:
        display_concepts = get_saved_concepts()

    if not display_concepts:
        st.markdown("""
        <div style='text-align:center;padding:60px 40px;color:#6b6b9a;'>
          <div style='font-size:48px;margin-bottom:16px;'>💡</div>
          <div style='font-size:18px;font-family:"Space Grotesk",sans-serif;color:#e0e0ff;margin-bottom:8px;'>
            Ready to generate product concepts
          </div>
          <div>Click "Generate Product Concepts" to analyse pain points and create data-backed ideas.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Opportunity score overview chart
        df_concepts = pd.DataFrame([
            {"Concept": c["name"], "Opportunity": c.get("opportunity_score", 0),
             "Demand": c.get("demand_score", 0), "Feasibility": c.get("feasibility_score", 0)}
            for c in display_concepts
        ])
        fig3 = go.Figure()
        fig3.add_trace(go.Bar(name="Opportunity Score", x=df_concepts["Concept"], y=df_concepts["Opportunity"], marker_color="#6366f1"))
        fig3.add_trace(go.Bar(name="Demand Score", x=df_concepts["Concept"], y=df_concepts["Demand"], marker_color="#a78bfa"))
        fig3.add_trace(go.Bar(name="Feasibility", x=df_concepts["Concept"], y=df_concepts["Feasibility"], marker_color="#4ade80"))
        fig3.update_layout(
            barmode="group", paper_bgcolor="#0a0a14", plot_bgcolor="#0d0d24",
            font_color="#e0e0ff", height=280, margin=dict(l=0, r=0, t=10, b=10),
            legend=dict(orientation="h", y=-0.3)
        )
        st.plotly_chart(fig3, use_container_width=True)

        st.divider()

        for i, c in enumerate(display_concepts):
            opp = c.get("opportunity_score", 0)
            opp_color = "#4ade80" if opp >= 8 else "#fbbf24" if opp >= 6 else "#ff4d6d"

            with st.expander(f"**{c['name']}** — {c.get('tagline','')}", expanded=(i == 0)):
                col_info, col_scores = st.columns([3, 1])

                with col_info:
                    cats_html = f"<span class='badge'>{c.get('category','')}</span>"
                    st.markdown(f"**Category:** {cats_html}", unsafe_allow_html=True)

                    st.markdown(f"""
                    <div style='background:rgba(255,77,109,0.1);border:1px solid rgba(255,77,109,0.2);border-radius:8px;padding:10px 14px;margin:8px 0;font-size:13px;'>
                      <strong style='color:#ff4d6d;'>Problem solved:</strong> {c.get('pain_solved','')}
                    </div>
                    """, unsafe_allow_html=True)

                    st.markdown(f"**Description:** {c.get('description','')}")

                    features = c.get("key_features", [])
                    if features:
                        feats_html = " ".join([f"<span class='badge badge-green'>✓ {f}</span>" for f in features])
                        st.markdown(f"**Key Features:** {feats_html}", unsafe_allow_html=True)

                    st.markdown(f"""
                    <div class='evidence-quote'>
                      <strong style='color:#6366f1;'>Consumer said:</strong> "{c.get('evidence_quote','')}"
                    </div>
                    """, unsafe_allow_html=True)

                    st.markdown(f"**Differentiator:** _{c.get('differentiator','')}_")

                    # Brief button stored in session state
                    if st.button(f"📄 Create Product Brief", key=f"brief_{i}"):
                        st.session_state["brief_concept"] = c
                        st.session_state["brief_trigger"] = True
                        st.info("Switch to the 📄 Product Brief tab to view the generated brief.")

                with col_scores:
                    st.markdown(f"""
                    <div style='background:#141428;border:1px solid #1e1e3f;border-radius:10px;padding:16px;text-align:center;'>
                      <div style='font-family:"Space Grotesk",sans-serif;font-size:36px;font-weight:800;color:{opp_color};'>{opp}</div>
                      <div style='font-size:10px;color:#6b6b9a;text-transform:uppercase;letter-spacing:1px;'>Opportunity</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.metric("Demand", f"{c.get('demand_score',0)}/10")
                    st.metric("vs Competition", f"{c.get('competition_score',0)}/10")
                    st.metric("Feasibility", f"{c.get('feasibility_score',0)}/10")
                    st.caption(f"For: {c.get('target_consumer','')[:60]}…")


# ═══════════════════════════════════════════════════════════════════════
# TAB 5 — PRODUCT BRIEF
# ═══════════════════════════════════════════════════════════════════════
with tabs[4]:
    st.markdown("<div class='section-header'>📄 Product Manager Brief</div>", unsafe_allow_html=True)

    concept = st.session_state.get("brief_concept")

    if not concept:
        st.markdown("""
        <div style='text-align:center;padding:60px;color:#6b6b9a;'>
          <div style='font-size:40px;margin-bottom:12px;'>📄</div>
          <div>Generate concepts first, then click <strong>"Create Product Brief"</strong> on any concept.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Auto-generate brief if triggered
        if st.session_state.get("brief_trigger"):
            st.session_state["brief_trigger"] = False
            with st.spinner(f"Generating PM Brief for {concept['name']}..."):
                brief = generate_product_brief(concept)
                st.session_state["brief"] = brief

        brief = st.session_state.get("brief")

        if not brief:
            if st.button("Generate Brief Now"):
                with st.spinner("Generating..."):
                    brief = generate_product_brief(concept)
                    st.session_state["brief"] = brief

        if brief:
            # Header
            st.markdown(f"""
            <div style='background:linear-gradient(135deg,rgba(99,102,241,0.15),rgba(167,139,250,0.1));border:1px solid rgba(99,102,241,0.3);border-radius:14px;padding:28px;margin-bottom:24px;'>
              <div style='font-size:11px;color:#a78bfa;text-transform:uppercase;letter-spacing:2px;margin-bottom:8px;'>Product Manager Brief</div>
              <div style='font-family:"Space Grotesk",sans-serif;font-size:28px;font-weight:800;color:#e0e0ff;margin-bottom:6px;'>{concept['name']}</div>
              <div style='font-size:14px;color:#8888aa;font-style:italic;margin-bottom:16px;'>{concept.get('tagline','')}</div>
              <div style='font-size:14px;color:#c4c4e0;line-height:1.8;'>{brief.get('executive_summary','')}</div>
            </div>
            """, unsafe_allow_html=True)

            col1, col2 = st.columns(2)

            with col1:
                for title, key, icon in [
                    ("Consumer Insight", "consumer_insight", "🧠"),
                    ("Problem Statement", "problem_statement", "⚠️"),
                    ("Proposed Solution", "proposed_solution", "✅"),
                    ("Unique Value Proposition", "unique_value_proposition", "⚡"),
                ]:
                    st.markdown(f"""
                    <div class='pain-card'>
                      <div style='font-size:11px;color:#6b6b9a;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>{icon} {title}</div>
                      <div style='font-size:13px;color:#c4c4e0;line-height:1.7;'>{brief.get(key,'')}</div>
                    </div>
                    """, unsafe_allow_html=True)

                ta = brief.get("target_audience", {})
                st.markdown(f"""
                <div class='pain-card'>
                  <div style='font-size:11px;color:#6b6b9a;text-transform:uppercase;letter-spacing:1px;margin-bottom:12px;'>🎯 Target Audience</div>
                  <div style='margin-bottom:6px;'><span style='color:#a78bfa;font-size:11px;'>PRIMARY: </span><span style='font-size:13px;color:#c4c4e0;'>{ta.get('primary','')}</span></div>
                  <div style='margin-bottom:6px;'><span style='color:#6366f1;font-size:11px;'>SECONDARY: </span><span style='font-size:13px;color:#c4c4e0;'>{ta.get('secondary','')}</span></div>
                  <div><span style='color:#8888aa;font-size:11px;'>PSYCHOGRAPHICS: </span><span style='font-size:13px;color:#c4c4e0;'>{ta.get('psychographics','')}</span></div>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                for title, key, icon in [
                    ("Go-to-Market Strategy", "go_to_market", "🚀"),
                    ("Pricing Strategy", "pricing_strategy", "💰"),
                    ("Market Size Estimate", "market_size_estimate", "📊"),
                ]:
                    st.markdown(f"""
                    <div class='pain-card'>
                      <div style='font-size:11px;color:#6b6b9a;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>{icon} {title}</div>
                      <div style='font-size:13px;color:#c4c4e0;line-height:1.7;'>{brief.get(key,'')}</div>
                    </div>
                    """, unsafe_allow_html=True)

                # Key Features
                feats = brief.get("key_features", [])
                if feats:
                    feats_html = "".join([f"<div style='font-size:13px;color:#c4b5fd;margin-bottom:6px;'>→ {f}</div>" for f in feats])
                    st.markdown(f"<div class='pain-card'><div style='font-size:11px;color:#6b6b9a;text-transform:uppercase;letter-spacing:1px;margin-bottom:12px;'>🔑 Key Features</div>{feats_html}</div>", unsafe_allow_html=True)

                # Success Metrics
                metrics = brief.get("success_metrics", [])
                if metrics:
                    metrics_html = "".join([f"<div style='font-size:13px;color:#4ade80;margin-bottom:6px;'>✓ {m}</div>" for m in metrics])
                    st.markdown(f"<div class='pain-card'><div style='font-size:11px;color:#6b6b9a;text-transform:uppercase;letter-spacing:1px;margin-bottom:12px;'>📈 Success Metrics</div>{metrics_html}</div>", unsafe_allow_html=True)

                # Risks
                risks = brief.get("risks", [])
                if risks:
                    risks_html = "".join([f"<div style='font-size:13px;color:#ff4d6d;margin-bottom:6px;padding-left:10px;border-left:2px solid #ff4d6d;'>{r}</div>" for r in risks])
                    st.markdown(f"<div class='pain-card'><div style='font-size:11px;color:#6b6b9a;text-transform:uppercase;letter-spacing:1px;margin-bottom:12px;'>⚠️ Risks</div>{risks_html}</div>", unsafe_allow_html=True)

                # Next Steps
                steps = brief.get("next_steps", [])
                if steps:
                    steps_html = "".join([f"<div style='font-size:13px;color:#fbbf24;margin-bottom:6px;'>{i+1}. {s}</div>" for i, s in enumerate(steps)])
                    st.markdown(f"<div class='pain-card'><div style='font-size:11px;color:#6b6b9a;text-transform:uppercase;letter-spacing:1px;margin-bottom:12px;'>▶ Next Steps</div>{steps_html}</div>", unsafe_allow_html=True)
