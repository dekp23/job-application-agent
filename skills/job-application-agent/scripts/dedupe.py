#!/usr/bin/env python3
"""Check candidate job URLs against an Application Tracker CSV export.

Usage:
    python dedupe.py <tracker.csv> <urls.txt> [--company-role "Company|Role" ...]

tracker.csv  CSV with at least URL, Company, Role, Status columns (header names
             are matched case-insensitively).
urls.txt     One URL per line. Optionally "URL<TAB>Company<TAB>Role" to enable
             the company+role likely-duplicate check.

Prints one line per candidate:  NEW | DUPLICATE | LIKELY_DUP | PREV_SKIPPED  <tab> url <tab> reason
Standard library only, so it runs anywhere Python 3.8+ does.
"""
import csv
import re
import sys
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

KEEP_PARAMS = {"gh_jid", "jobid", "jid", "id", "token", "job", "jobreq", "req"}
LOCALE_RE = re.compile(r"/[a-z]{2}-[a-z]{2}(?=/)", re.I)
REQ_ID_RES = [
    re.compile(r"(?<![a-z0-9])(?:JR|REQ|R)[-_]?\d{4,}(?![0-9])", re.I),  # Workday-style JR123456
    re.compile(r"gh_jid=(\d+)", re.I),                            # Greenhouse embed
    re.compile(r"/jobs/(\d{5,})"),                                # Greenhouse board
    re.compile(r"jobs\.lever\.co/[^/]+/([0-9a-f-]{36})", re.I),  # Lever
    re.compile(r"ashbyhq\.com/[^/]+/([0-9a-f-]{36})", re.I),      # Ashby
]
SKIP_FIT_STATUSES = ("skipped - fit",)


def normalize_url(url: str) -> str:
    url = url.strip()
    if not url:
        return ""
    if "://" not in url:
        url = "https://" + url
    parts = urlsplit(url)
    host = parts.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    path = LOCALE_RE.sub("", parts.path)
    path = re.sub(r"/apply(/.*)?$", "", path)  # Workday/Lever apply suffixes
    path = path.rstrip("/")
    query = [(k, v) for k, v in parse_qsl(parts.query) if k.lower() in KEEP_PARAMS]
    return urlunsplit(("https", host, path, urlencode(sorted(query)), ""))


def req_id(url: str):
    for rx in REQ_ID_RES:
        m = rx.search(url)
        if m:
            return (m.group(1) if rx.groups else m.group(0)).lower()
    return None


def norm_text(s: str) -> str:
    s = re.sub(r"\([^)]*\)", " ", s or "")  # drop "(Summer 2027)", "(NYC)"
    s = re.sub(r"[^a-z0-9 ]+", " ", s.lower())
    return re.sub(r"\s+", " ", s).strip()


def load_tracker(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = {c.lower().strip(): c for c in (reader.fieldnames or [])}
        def get(row, name):
            c = cols.get(name)
            return (row.get(c) or "").strip() if c else ""
        rows = []
        for row in reader:
            url = get(row, "url")
            rows.append({
                "url": normalize_url(url) if url else "",
                "req": req_id(url) if url else None,
                "company": norm_text(get(row, "company")),
                "role": norm_text(get(row, "role")),
                "status": get(row, "status").lower(),
            })
        return rows


def check(rows, url, company="", role=""):
    nurl, rid = normalize_url(url), req_id(url)
    ncomp, nrole = norm_text(company), norm_text(role)
    prev_fit_skip = None
    for r in rows:
        same = (nurl and r["url"] == nurl) or (
            rid and r["req"] == rid and (not ncomp or r["company"] == ncomp))
        if not same:
            continue
        if r["status"].startswith(SKIP_FIT_STATUSES):
            prev_fit_skip = r  # may be retried; agent applies the 90-day rule
            continue
        why = "same URL" if nurl and r["url"] == nurl else f"same job ID {rid}"
        return "DUPLICATE", f"{why} (status: {r['status'] or 'n/a'})"
    if prev_fit_skip:
        return "PREV_SKIPPED", f"earlier fit skip ({prev_fit_skip['status']})"
    if ncomp and nrole:
        for r in rows:
            if r["company"] == ncomp and r["role"] == nrole:
                return "LIKELY_DUP", f"same company+role (status: {r['status'] or 'n/a'})"
    return "NEW", ""


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    rows = load_tracker(argv[1])
    with open(argv[2], encoding="utf-8") as f:
        for line in f:
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            fields = line.rstrip("\n").split("\t")
            url = fields[0]
            company = fields[1] if len(fields) > 1 else ""
            role = fields[2] if len(fields) > 2 else ""
            verdict, reason = check(rows, url, company, role)
            print(f"{verdict}\t{url.strip()}\t{reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
