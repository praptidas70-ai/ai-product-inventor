"""
analysis.py — Pain Point Detection Engine
"""
from data import PAIN_CLUSTERS, MARKET_GAPS, SAMPLE_REVIEWS, SAMPLE_SOCIAL


def detect_consumer_pain_points(category_filter=None, severity_filter=None):
    """
    Returns validated pain point clusters, optionally filtered.
    In production this would run NLP over the DB; here uses pre-clustered data.
    """
    clusters = PAIN_CLUSTERS[:]

    if category_filter and category_filter != "All":
        clusters = [c for c in clusters if category_filter in c["categories"]]

    if severity_filter and severity_filter != "All":
        clusters = [c for c in clusters if c["severity"] == severity_filter]

    # Enrich each cluster with full evidence objects
    enriched = []
    for cluster in clusters:
        review_evidence = [r for r in SAMPLE_REVIEWS if r["id"] in cluster["evidence_review_ids"]]
        social_evidence = [s for s in SAMPLE_SOCIAL if s["id"] in cluster["evidence_social_ids"]]
        enriched.append({**cluster, "review_evidence": review_evidence, "social_evidence": social_evidence})

    return enriched


def get_market_gaps(category_filter=None):
    gaps = MARKET_GAPS[:]
    if category_filter and category_filter != "All":
        gaps = [g for g in gaps if g["category"] == category_filter]
    return gaps


def get_top_pain_points_for_generation():
    """Returns highest-severity clusters formatted for the concept generator prompt."""
    high = [c for c in PAIN_CLUSTERS if c["severity"] == "high"]
    result = []
    for p in high:
        reviews = [r for r in SAMPLE_REVIEWS if r["id"] in p["evidence_review_ids"]]
        social = [s for s in SAMPLE_SOCIAL if s["id"] in p["evidence_social_ids"]]
        result.append({
            "pain_point": p["pain_point"],
            "frequency": p["frequency"],
            "categories": p["categories"],
            "review_quotes": [r["review_text"][:120] for r in reviews],
            "social_quotes": [s["post_text"][:120] for s in social],
        })
    return result
