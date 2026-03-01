"""
Transcript AI Keyword Detection Program

Reads Capital IQ conference call transcripts (JSON format) and identifies
paragraphs/excerpts containing AI-related keywords. Outputs structured results
for further NLP analysis per the research proposal specifications.

Key features:
  - Loads AI keyword dictionary from ai_keywords.py
  - Parses JSON transcripts with component-level structure
  - Identifies which segment each excerpt belongs to (Prepared Remarks vs Q&A)
  - Extracts matching excerpts with full metadata
  - Exports results to CSV and a summary report

Usage:
    python transcript_ai_detector.py [--input_dir DIR] [--output_dir DIR]
"""

import json
import os
import re
import csv
import argparse
from datetime import datetime
from collections import defaultdict

from ai_keywords import (
    get_all_keywords,
    get_keyword_category,
    ALL_ADJECTIVAL_COMPOUNDS,
    CORE_AI_TERMS,
)


# ── Segment classification ────────────────────────────────────────────────────
# Based on Capital IQ transcript componenttypename values
PREPARED_REMARKS_TYPES = {
    "Presenter Speech",
    "Presentation Operator Message",
}

QA_TYPES = {
    "Question",
    "Answer",
    "Question and Answer Operator Message",
}


def classify_segment(component_type):
    """Classify a component as 'Prepared Remarks' or 'Q&A'."""
    if component_type in PREPARED_REMARKS_TYPES:
        return "Prepared Remarks"
    elif component_type in QA_TYPES:
        return "Q&A"
    else:
        return "Other"


def classify_speaker_role(component_type):
    """Classify the speaker role from the component type."""
    mapping = {
        "Presenter Speech": "Management",
        "Presentation Operator Message": "Operator",
        "Answer": "Management",
        "Question": "Analyst",
        "Question and Answer Operator Message": "Operator",
    }
    return mapping.get(component_type, "Unknown")


# ── Keyword matching ──────────────────────────────────────────────────────────

def build_keyword_patterns(keywords):
    """Build compiled regex patterns for each keyword.

    Uses word boundaries for short terms, but handles hyphenated compounds
    and multi-word phrases correctly.
    """
    patterns = {}
    for kw in keywords:
        # Escape special regex characters in the keyword
        escaped = re.escape(kw)
        # For hyphenated terms like "AI-powered", also match "AI powered" (no hyphen)
        if "-" in kw:
            escaped_flexible = escaped.replace(r"\-", r"[\s\-]")
            pattern = re.compile(r"\b" + escaped_flexible + r"\b", re.IGNORECASE)
        else:
            pattern = re.compile(r"\b" + escaped + r"\b", re.IGNORECASE)
        patterns[kw] = pattern
    return patterns


def find_keywords_in_text(text, patterns):
    """Find all matching keywords in a text block.

    Returns a list of dicts: [{keyword, category, match_text, start, end}, ...]
    """
    matches = []
    for kw, pattern in patterns.items():
        for m in pattern.finditer(text):
            matches.append({
                "keyword": kw,
                "category": get_keyword_category(kw),
                "match_text": m.group(),
                "start": m.start(),
                "end": m.end(),
            })
    return matches


# ── Transcript parsing ────────────────────────────────────────────────────────

def load_transcript(filepath):
    """Load a single JSON transcript file."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def process_transcript(transcript_data, keyword_patterns):
    """Process a single transcript and return AI-containing excerpts.

    Returns a list of dicts with full metadata for each matching component.
    """
    results = []

    transcript_id = transcript_data.get("transcriptid", "")
    company_id = transcript_data.get("companyid", "")
    company_name = transcript_data.get("companyname", "")
    headline = transcript_data.get("headline", "")
    call_date = transcript_data.get("mostimportantdate", "")

    components = transcript_data.get("components", [])
    # Sort by componentorder
    components_sorted = sorted(components, key=lambda c: c.get("componentorder", 0))

    total_word_count = 0
    for comp in components_sorted:
        text = comp.get("text", "")
        total_word_count += len(text.split())

    for comp in components_sorted:
        text = comp.get("text", "")
        if not text.strip():
            continue

        matches = find_keywords_in_text(text, keyword_patterns)
        if not matches:
            continue

        component_type = comp.get("componenttypename", "")
        segment = classify_segment(component_type)
        speaker_role = classify_speaker_role(component_type)

        # Deduplicate matched keywords
        unique_keywords = list({m["keyword"] for m in matches})
        unique_categories = list({m["category"] for m in matches})

        results.append({
            "transcript_id": transcript_id,
            "company_id": company_id,
            "company_name": company_name,
            "headline": headline,
            "call_date": call_date,
            "component_id": comp.get("componentid", ""),
            "component_order": comp.get("componentorder", ""),
            "component_type": component_type,
            "segment": segment,
            "speaker_name": comp.get("personname", ""),
            "speaker_role": speaker_role,
            "speaker_company": comp.get("companyofperson", ""),
            "text": text,
            "word_count": len(text.split()),
            "matched_keywords": "; ".join(sorted(unique_keywords)),
            "keyword_count": len(unique_keywords),
            "match_count": len(matches),
            "keyword_categories": "; ".join(sorted(set(unique_categories))),
            "total_transcript_words": total_word_count,
        })

    return results


# ── Transcript-level summary ──────────────────────────────────────────────────

def build_transcript_summary(transcript_data, excerpt_results):
    """Build a transcript-level summary row."""
    transcript_id = transcript_data.get("transcriptid", "")
    company_name = transcript_data.get("companyname", "")
    call_date = transcript_data.get("mostimportantdate", "")
    headline = transcript_data.get("headline", "")

    components = transcript_data.get("components", [])
    total_components = len(components)
    total_words = sum(len(c.get("text", "").split()) for c in components)

    ai_components = len(excerpt_results)
    ai_in_prepared = sum(1 for r in excerpt_results if r["segment"] == "Prepared Remarks")
    ai_in_qa = sum(1 for r in excerpt_results if r["segment"] == "Q&A")

    all_keywords = set()
    for r in excerpt_results:
        for kw in r["matched_keywords"].split("; "):
            if kw:
                all_keywords.add(kw)

    ai_word_count = sum(r["word_count"] for r in excerpt_results)

    return {
        "transcript_id": transcript_id,
        "company_name": company_name,
        "call_date": call_date,
        "headline": headline,
        "total_components": total_components,
        "total_words": total_words,
        "ai_containing_components": ai_components,
        "ai_in_prepared_remarks": ai_in_prepared,
        "ai_in_qa": ai_in_qa,
        "unique_ai_keywords_found": len(all_keywords),
        "ai_keywords_list": "; ".join(sorted(all_keywords)),
        "ai_word_count": ai_word_count,
        "ai_word_proportion": round(ai_word_count / total_words, 4) if total_words > 0 else 0,
        "has_ai_content": 1 if ai_components > 0 else 0,
    }


# ── Main processing pipeline ─────────────────────────────────────────────────

def process_all_transcripts(input_dir, output_dir):
    """Process all JSON transcripts in a directory."""
    os.makedirs(output_dir, exist_ok=True)

    # Build keyword patterns
    all_keywords = get_all_keywords()
    patterns = build_keyword_patterns(all_keywords)
    print(f"Loaded {len(all_keywords)} unique AI keywords")

    # Find all transcript JSON files
    json_files = sorted([
        f for f in os.listdir(input_dir)
        if f.endswith(".json")
    ])
    print(f"Found {len(json_files)} transcript files in {input_dir}\n")

    all_excerpts = []
    all_summaries = []

    for filename in json_files:
        filepath = os.path.join(input_dir, filename)
        print(f"Processing: {filename}")

        transcript_data = load_transcript(filepath)
        excerpts = process_transcript(transcript_data, patterns)
        summary = build_transcript_summary(transcript_data, excerpts)

        all_excerpts.extend(excerpts)
        all_summaries.append(summary)

        # Print per-file summary
        company = transcript_data.get("companyname", "Unknown")
        date = transcript_data.get("mostimportantdate", "Unknown")
        print(f"  Company: {company}")
        print(f"  Date: {date}")
        print(f"  AI excerpts found: {len(excerpts)}")
        if excerpts:
            kws = set()
            for e in excerpts:
                for k in e["matched_keywords"].split("; "):
                    if k:
                        kws.add(k)
            print(f"  Keywords matched: {', '.join(sorted(kws))}")
        print()

    # ── Write CSV outputs ─────────────────────────────────────────────────

    # 1. Detailed excerpts CSV
    excerpts_path = os.path.join(output_dir, "ai_excerpts.csv")
    if all_excerpts:
        fieldnames = list(all_excerpts[0].keys())
        with open(excerpts_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(all_excerpts)
        print(f"Wrote {len(all_excerpts)} excerpts to {excerpts_path}")
    else:
        print("No AI-related excerpts found across any transcripts.")

    # 2. Transcript-level summary CSV
    summary_path = os.path.join(output_dir, "transcript_summaries.csv")
    if all_summaries:
        fieldnames = list(all_summaries[0].keys())
        with open(summary_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(all_summaries)
        print(f"Wrote {len(all_summaries)} transcript summaries to {summary_path}")

    # 3. Print overall summary report
    print("\n" + "=" * 70)
    print("OVERALL SUMMARY REPORT")
    print("=" * 70)
    print(f"Total transcripts processed:      {len(json_files)}")
    transcripts_with_ai = sum(1 for s in all_summaries if s["has_ai_content"])
    print(f"Transcripts with AI content:      {transcripts_with_ai}")
    print(f"Transcripts without AI content:   {len(json_files) - transcripts_with_ai}")
    print(f"Total AI-containing components:   {len(all_excerpts)}")

    if all_excerpts:
        prepared = sum(1 for e in all_excerpts if e["segment"] == "Prepared Remarks")
        qa = sum(1 for e in all_excerpts if e["segment"] == "Q&A")
        print(f"  - In Prepared Remarks:          {prepared}")
        print(f"  - In Q&A:                       {qa}")

        # Keyword frequency
        kw_freq = defaultdict(int)
        for e in all_excerpts:
            for kw in e["matched_keywords"].split("; "):
                if kw:
                    kw_freq[kw] += 1

        print(f"\nTop AI keywords by frequency:")
        for kw, count in sorted(kw_freq.items(), key=lambda x: -x[1])[:20]:
            cat = get_keyword_category(kw)
            print(f"  {kw:30s}  count={count:3d}  category={cat}")

        # Category breakdown
        cat_freq = defaultdict(int)
        for kw, count in kw_freq.items():
            cat = get_keyword_category(kw)
            cat_freq[cat] += count
        print(f"\nKeyword matches by category:")
        for cat, count in sorted(cat_freq.items(), key=lambda x: -x[1]):
            print(f"  {cat:25s}  {count}")

    print("\n" + "=" * 70)
    print(f"Results saved to: {output_dir}")
    print("=" * 70)

    return all_excerpts, all_summaries


# ── CLI entrypoint ────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Detect AI-related keywords in conference call transcripts"
    )
    parser.add_argument(
        "--input_dir",
        default="example_transcripts",
        help="Directory containing JSON transcript files (default: example_transcripts)",
    )
    parser.add_argument(
        "--output_dir",
        default="output",
        help="Directory for output CSV files (default: output)",
    )
    args = parser.parse_args()

    print("=" * 70)
    print("AI KEYWORD DETECTION IN CONFERENCE CALL TRANSCRIPTS")
    print(f"Run time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    print()

    process_all_transcripts(args.input_dir, args.output_dir)


if __name__ == "__main__":
    main()
