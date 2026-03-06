"""
concept_generator.py — Product Concept Generator using Claude API
"""
import os
import json
import anthropic
from analysis import get_top_pain_points_for_generation, get_market_gaps

FALLBACK_CONCEPTS = [
    {
        "name": "SkinTone SPF 50+",
        "tagline": "Sunscreen finally built for brown skin",
        "target_consumer": "South Asian women aged 18–40",
        "pain_solved": "White cast and pilling on darker skin tones",
        "description": "A mineral-hybrid SPF 50+ formulated exclusively for Fitzpatrick IV–VI skin tones. Zero white cast, non-pilling under makeup, with adaptive tint technology that adjusts to 6 skin shades.",
        "key_features": ["Adaptive skin-tone tint", "No white cast formula", "Makeup-compatible texture", "PA++++ UVA protection"],
        "differentiator": "First Indian brand to clinically test exclusively on melanin-rich skin",
        "demand_score": 9.1, "competition_score": 3.2, "feasibility_score": 8.0, "opportunity_score": 9.2,
        "category": "Skincare",
        "evidence_quote": "I've tried 12 different sunscreens. Western brands just don't formulate for us."
    },
    {
        "name": "RetinolRamp Kit",
        "tagline": "The only retinol that teaches you how to use it",
        "target_consumer": "Skincare beginners aged 22–35",
        "pain_solved": "Skin damage from incorrect retinol application",
        "description": "A 12-week progressive retinol system starting at 0.025% that scales up based on skin tolerance. Includes a guided protocol card and QR-linked skin-tracking journal.",
        "key_features": ["3-stage concentration system", "Beginner protocol guide", "Skin tolerance tracker", "Barrier-support serum included"],
        "differentiator": "Only retinol brand with built-in onboarding protocol preventing burn-out",
        "demand_score": 8.7, "competition_score": 4.5, "feasibility_score": 7.2, "opportunity_score": 8.5,
        "category": "Skincare",
        "evidence_quote": "I burned my face because nobody told me to start with 2x per week."
    },
    {
        "name": "RootResults 90",
        "tagline": "Hair growth you can measure, not just believe",
        "target_consumer": "Men and women with hair thinning aged 25–45",
        "pain_solved": "No visible results from hair supplements within expected timeframe",
        "description": "A clinically-dosed hair health stack with a 90-day photo-tracking app that measures actual hair density change every 30 days using your phone camera.",
        "key_features": ["Clinically-dosed DHT blockers", "90-day density tracker app", "Monthly progress reports", "Money-back density guarantee"],
        "differentiator": "First supplement brand with a measurable efficacy guarantee backed by app data",
        "demand_score": 8.9, "competition_score": 5.1, "feasibility_score": 7.5, "opportunity_score": 8.3,
        "category": "Hair Care",
        "evidence_quote": "Supplement companies are lying to us. I want one that shows actual before/after studies."
    },
]


def generate_product_concepts() -> list:
    """
    Calls Claude API to generate product concepts from validated pain points.
    Falls back to hardcoded concepts if API key not set.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        return FALLBACK_CONCEPTS

    top_pains = get_top_pain_points_for_generation()
    gaps = get_market_gaps()

    pain_text = "\n\n".join([
        f"Pain: \"{p['pain_point']}\" (frequency: {p['frequency']}, categories: {', '.join(p['categories'])})\n"
        f"Reviews: {' | '.join(p['review_quotes'])}\n"
        f"Social: {' | '.join(p['social_quotes'])}"
        for p in top_pains
    ])

    gap_text = "\n".join([g["opportunity"] for g in gaps])

    prompt = f"""You are a D2C consumer product strategist. Based on REAL consumer pain points from product reviews and Reddit, generate 5 innovative product concepts. Each concept must directly solve a validated consumer problem.

VALIDATED PAIN POINTS FROM DATA:
{pain_text}

MARKET GAPS DETECTED:
{gap_text}

Generate exactly 5 product concepts. Return ONLY valid JSON array, no markdown, no explanation:
[
  {{
    "name": "Product name",
    "tagline": "One line tagline",
    "target_consumer": "Who this is for",
    "pain_solved": "Exact pain point this solves",
    "description": "2-3 sentence product description",
    "key_features": ["feature 1", "feature 2", "feature 3", "feature 4"],
    "differentiator": "What makes this unique vs existing products",
    "demand_score": 8.5,
    "competition_score": 4.2,
    "feasibility_score": 7.8,
    "opportunity_score": 8.1,
    "category": "category name",
    "evidence_quote": "Real consumer quote that proves this need"
  }}
]"""

    try:
        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )
        raw = message.content[0].text.strip()
        raw = raw.replace("```json", "").replace("```", "").strip()
        return json.loads(raw)
    except Exception as e:
        print(f"[concept_generator] API error: {e}")
        return FALLBACK_CONCEPTS


def generate_product_brief(concept: dict) -> dict:
    """
    Generates a full Product Manager Brief for a given concept.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        return _fallback_brief(concept)

    prompt = f"""You are a senior product manager at a D2C consumer brand. Write a comprehensive Product Brief for:

Name: {concept['name']}
Tagline: {concept['tagline']}
Pain Solved: {concept['pain_solved']}
Description: {concept['description']}
Key Features: {', '.join(concept.get('key_features', []))}
Evidence Quote: "{concept.get('evidence_quote', '')}"
Category: {concept['category']}
Opportunity Score: {concept.get('opportunity_score', 'N/A')}/10

Return ONLY valid JSON, no markdown:
{{
  "executive_summary": "2-3 sentences",
  "consumer_insight": "Deep insight about WHY this need exists",
  "target_audience": {{
    "primary": "Primary segment",
    "secondary": "Secondary segment",
    "psychographics": "Key traits and behaviors"
  }},
  "problem_statement": "Clear problem articulation",
  "proposed_solution": "Detailed solution",
  "unique_value_proposition": "One UVP sentence",
  "key_features": ["feature with rationale 1", "feature with rationale 2", "feature with rationale 3", "feature with rationale 4"],
  "go_to_market": "Initial GTM strategy",
  "pricing_strategy": "Pricing recommendation",
  "success_metrics": ["metric 1", "metric 2", "metric 3"],
  "risks": ["risk 1", "risk 2"],
  "next_steps": ["step 1", "step 2", "step 3"],
  "market_size_estimate": "TAM/SAM estimate"
}}"""

    try:
        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )
        raw = message.content[0].text.strip()
        raw = raw.replace("```json", "").replace("```", "").strip()
        return json.loads(raw)
    except Exception as e:
        print(f"[concept_generator] Brief API error: {e}")
        return _fallback_brief(concept)


def _fallback_brief(concept: dict) -> dict:
    return {
        "executive_summary": f"{concept['name']} addresses a validated, high-frequency consumer pain point. The opportunity score of {concept.get('opportunity_score', 'N/A')}/10 reflects strong demand with limited direct competition.",
        "consumer_insight": "Consumers are actively frustrated with current solutions and creating DIY workarounds — a clear market gap existing brands have failed to fill.",
        "target_audience": {
            "primary": concept.get("target_consumer", "TBD"),
            "secondary": "Gift purchasers for primary segment",
            "psychographics": "Research-driven, ingredient-aware, willing to pay premium for proven efficacy"
        },
        "problem_statement": concept.get("pain_solved", ""),
        "proposed_solution": concept.get("description", ""),
        "unique_value_proposition": concept.get("differentiator", ""),
        "key_features": concept.get("key_features", []),
        "go_to_market": "D2C launch via Instagram/Reddit community seeding, followed by Nykaa listing at month 3",
        "pricing_strategy": "Premium positioning at 20–30% above category average, justified by clinical differentiation",
        "success_metrics": ["90-day repurchase rate >40%", "NPS > 65", "Organic review volume > 500 in first 6 months"],
        "risks": ["Manufacturing complexity of novel format", "Consumer education investment required upfront"],
        "next_steps": ["Commission consumer validation study (n=200)", "Source 3 contract manufacturers", "Build MVP for D2C beta test"],
        "market_size_estimate": "₹800Cr TAM in India, ₹120Cr addressable SAM in Year 1"
    }
