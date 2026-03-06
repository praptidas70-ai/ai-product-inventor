"""
database.py — SQLite storage layer for consumer_insights.db
"""
import sqlite3
import json
from datetime import datetime

DB_PATH = "consumer_insights.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS product_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT,
            brand TEXT,
            rating INTEGER,
            review_text TEXT,
            category TEXT,
            date TEXT,
            source TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS social_discussions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform TEXT,
            community TEXT,
            post_text TEXT,
            date TEXT,
            engagement INTEGER
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS detected_pain_points (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pain_point TEXT,
            frequency INTEGER,
            source_count INTEGER,
            categories TEXT,
            severity TEXT,
            created_at TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS product_concepts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            tagline TEXT,
            category TEXT,
            pain_solved TEXT,
            description TEXT,
            key_features TEXT,
            differentiator TEXT,
            demand_score REAL,
            competition_score REAL,
            feasibility_score REAL,
            opportunity_score REAL,
            evidence_quote TEXT,
            target_consumer TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def seed_sample_data():
    """Seed the database with sample data if tables are empty."""
    from data import SAMPLE_REVIEWS, SAMPLE_SOCIAL, PAIN_CLUSTERS

    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM product_reviews")
    if c.fetchone()[0] == 0:
        for r in SAMPLE_REVIEWS:
            c.execute(
                "INSERT INTO product_reviews (product_name, brand, rating, review_text, category, date, source) VALUES (?,?,?,?,?,?,?)",
                (r["product_name"], r["brand"], r["rating"], r["review_text"], r["category"], r["date"], r["source"])
            )

    c.execute("SELECT COUNT(*) FROM social_discussions")
    if c.fetchone()[0] == 0:
        for s in SAMPLE_SOCIAL:
            c.execute(
                "INSERT INTO social_discussions (platform, community, post_text, date, engagement) VALUES (?,?,?,?,?)",
                (s["platform"], s["community"], s["post_text"], s["date"], s["engagement"])
            )

    conn.commit()
    conn.close()


def save_concepts(concepts: list):
    conn = get_connection()
    c = conn.cursor()
    now = datetime.now().isoformat()
    for concept in concepts:
        c.execute("""
            INSERT INTO product_concepts
            (name, tagline, category, pain_solved, description, key_features, differentiator,
             demand_score, competition_score, feasibility_score, opportunity_score, evidence_quote, target_consumer, created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            concept.get("name"), concept.get("tagline"), concept.get("category"),
            concept.get("pain_solved"), concept.get("description"),
            json.dumps(concept.get("key_features", [])),
            concept.get("differentiator"), concept.get("demand_score"),
            concept.get("competition_score"), concept.get("feasibility_score"),
            concept.get("opportunity_score"), concept.get("evidence_quote"),
            concept.get("target_consumer"), now
        ))
    conn.commit()
    conn.close()


def get_all_reviews():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM product_reviews ORDER BY rating ASC")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_all_social():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM social_discussions ORDER BY engagement DESC")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_saved_concepts():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM product_concepts ORDER BY opportunity_score DESC")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    for r in rows:
        try:
            r["key_features"] = json.loads(r["key_features"])
        except Exception:
            r["key_features"] = []
    return rows
