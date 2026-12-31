#!/usr/bin/env python3
"""Fetch active SAM.gov RFPs & Contracting Officer contacts via Apify (zero dependencies).

Requires APIFY_TOKEN in the environment. Never prints or logs the token.
"""
import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

ENDPOINT = (
    "https://api.apify.com/v2/acts/open-registry-labs~us-sam-gov-contracts/"
    "run-sync-get-dataset-items"
)

CSV_FIELDS = [
    "solicitationNumber",
    "title",
    "noticeType",
    "department",
    "agency",
    "primaryNaics",
    "pscCode",
    "setAside",
    "responseDeadline",
    "placeOfPerformanceCity",
    "placeOfPerformanceState",
    "primaryContactName",
    "primaryContactEmail",
    "primaryContactPhone",
    "leadScore",
    "samUrl",
]


def parse_csv_arg(value: str | None) -> list[str]:
    if not value:
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


def build_payload(args: argparse.Namespace) -> dict:
    payload: dict = {
        "activeOnly": not args.include_inactive,
        "includeFullDetails": True,
        "maxResults": args.max_results,
    }
    if args.query:
        payload["query"] = args.query
    naics = parse_csv_arg(args.naics)
    if naics:
        payload["naicsCodes"] = naics
    set_asides = parse_csv_arg(args.set_aside)
    if set_asides:
        payload["setAsides"] = set_asides
    states = parse_csv_arg(args.states)
    if states:
        payload["states"] = states
    if args.posted_after:
        payload["postedAfter"] = args.posted_after
    return payload


def fetch_items(token: str, payload: dict) -> list[dict]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        ENDPOINT,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:300]
        raise RuntimeError(f"Apify API HTTP {exc.code}: {detail}") from exc
    if not isinstance(data, list):
        raise RuntimeError(f"Unexpected response shape: {type(data).__name__}")
    return data


def write_csv(items: list[dict], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for item in items:
            writer.writerow({k: item.get(k, "") for k in CSV_FIELDS})


def write_markdown_digest(items: list[dict], path: str, query: str | None) -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    heading = f"# SAM.gov RFP Digest ({now})"
    lines = [heading, ""]
    if query:
        lines.append(f"Filter query: `{query}`")
    lines.append(f"Total opportunities: **{len(items)}**")
    lines.append("")
    lines.append("| Score | Solicitation | Agency | NAICS | Set-Aside | Due | Contact |")
    lines.append("| ---: | --- | --- | --- | --- | --- | --- |")
    for item in sorted(items, key=lambda x: x.get("leadScore") or 0, reverse=True):
        sol = item.get("solicitationNumber") or item.get("opportunityId") or "N/A"
        title = (item.get("title") or "").replace("|", "\\|")[:60]
        url = item.get("samUrl") or ""
        sol_cell = f"[{sol}]({url}) — {title}" if url else f"{sol} — {title}"
        agency = (item.get("agency") or item.get("department") or "").replace("|", "\\|")
        naics = item.get("primaryNaics") or ""
        set_aside = item.get("setAside") or ""
        due = (item.get("responseDeadline") or "")[:10]
        contact = item.get("primaryContactEmail") or item.get("primaryContactName") or ""
        lines.append(
            f"| {item.get('leadScore', '')} | {sol_cell} | {agency} | {naics} | {set_aside} | {due} | {contact} |"
        )
    lines.append("")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch live SAM.gov RFP leads via Apify.")
    parser.add_argument("--query", help="Keyword filter (e.g., cybersecurity, software, AI)")
    parser.add_argument("--naics", help="Comma-separated NAICS codes/prefixes (e.g., 541511,541512)")
    parser.add_argument("--set-aside", help="Comma-separated set-asides (e.g., SBA,8A,SDVOSBC)")
    parser.add_argument("--states", help="Comma-separated 2-letter US state codes (e.g., VA,TX,CA)")
    parser.add_argument("--posted-after", help="Minimum posted date YYYY-MM-DD")
    parser.add_argument("--max-results", type=int, default=25, help="Max leads to return (default: 25)")
    parser.add_argument("--include-inactive", action="store_true", help="Include inactive notices")
    parser.add_argument("--csv", default="sam_rfps.csv", help="Output CSV path")
    parser.add_argument("--md", default="sam_rfps_digest.md", help="Output Markdown digest path")
    args = parser.parse_args()

    token = os.environ.get("APIFY_TOKEN", "").strip()
    if not token:
        print("Error: set APIFY_TOKEN in your environment.", file=sys.stderr)
        return 1

    payload = build_payload(args)
    items = fetch_items(token, payload)
    write_csv(items, args.csv)
    write_markdown_digest(items, args.md, args.query)
    print(f"Saved {len(items)} SAM.gov opportunities to {args.csv} and {args.md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
