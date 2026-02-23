"""
Import reelax_master.json into Supabase influencers table.

Usage:
  python scripts/import_reelax.py /path/to/reelax_master.json

Requires SUPABASE_URL and SUPABASE_SERVICE_KEY in .env
"""
import json
import sys
import os
import time
import math
from pathlib import Path

# Load env
from dotenv import load_dotenv
load_dotenv()

from supabase import create_client

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_KEY"]  # service key for bulk insert

BATCH_SIZE = 500  # Supabase max per request


def compute_tier(followers: int) -> str:
    if followers >= 1_000_000:
        return "mega"
    elif followers >= 200_000:
        return "macro"
    elif followers >= 50_000:
        return "mid"
    elif followers >= 10_000:
        return "micro"
    else:
        return "nano"


def map_profile(raw: dict) -> dict:
    """Map Reelax JSON profile → Supabase influencers row."""
    followers = raw.get("followers") or 0

    return {
        "source_id": raw["influencer_id"],
        "source": "reelax",
        "name": (raw.get("name") or "").strip()[:200] or None,
        "handle": raw["handle"].strip().lower(),
        "ig_link": raw.get("ig_link"),
        "gender": raw.get("gender"),
        "language": raw.get("language"),
        "city": raw.get("city_name"),
        "state": raw.get("state_name"),
        "verified": raw.get("verified", False),
        "has_email": raw.get("has_email", False),
        "has_phone": raw.get("has_phone", False),
        "primary_category": raw.get("primary_category"),
        "all_categories": raw.get("all_categories") or [],
        "followers": followers,
        "er": raw.get("er"),
        "avg_likes": raw.get("avg_likes"),
        "avg_comments": raw.get("avg_comments"),
        "avg_views": raw.get("avg_views"),
        "view_rate": raw.get("view_rate"),
        "content_count": int(raw["content_count"]) if raw.get("content_count") else None,
        "ranking": raw.get("ranking"),
        "tier": compute_tier(followers),
        "is_private": False,
        "enrichment_status": "basic",  # has metrics but no bio/email yet
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/import_reelax.py /path/to/reelax_master.json")
        sys.exit(1)

    filepath = Path(sys.argv[1])
    if not filepath.exists():
        print(f"File not found: {filepath}")
        sys.exit(1)

    print(f"Loading {filepath}...")
    with open(filepath, "r", encoding="utf-8") as f:
        profiles = json.load(f)

    print(f"Loaded {len(profiles):,} profiles")

    # Deduplicate by handle (keep first occurrence)
    seen_handles = set()
    unique = []
    for p in profiles:
        h = p.get("handle", "").strip().lower()
        if h and h not in seen_handles:
            seen_handles.add(h)
            unique.append(p)

    print(f"After dedup: {len(unique):,} unique handles")

    # Connect to Supabase
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

    total_batches = math.ceil(len(unique) / BATCH_SIZE)
    imported = 0
    errors = 0

    for i in range(0, len(unique), BATCH_SIZE):
        batch_num = (i // BATCH_SIZE) + 1
        batch = unique[i:i + BATCH_SIZE]

        rows = []
        for p in batch:
            try:
                rows.append(map_profile(p))
            except Exception as e:
                errors += 1
                if errors <= 10:
                    print(f"  ⚠ Skip {p.get('handle')}: {e}")

        if not rows:
            continue

        try:
            # upsert on handle — if handle exists, update metrics
            result = supabase.table("influencers").upsert(
                rows,
                on_conflict="handle"
            ).execute()

            imported += len(rows)

            # Progress
            pct = (batch_num / total_batches) * 100
            print(f"  [{batch_num}/{total_batches}] {pct:.0f}% — {imported:,} imported", end="\r")

        except Exception as e:
            errors += len(rows)
            print(f"\n  ✗ Batch {batch_num} failed: {str(e)[:100]}")
            time.sleep(2)  # back off on errors

        # Rate limit: ~2 batches per second
        time.sleep(0.5)

    print(f"\n\nDone!")
    print(f"  ✓ Imported: {imported:,}")
    print(f"  ✗ Errors: {errors:,}")
    print(f"  Total in DB: run `SELECT count(*) FROM influencers;` to verify")


if __name__ == "__main__":
    main()
