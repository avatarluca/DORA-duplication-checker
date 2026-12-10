
from __future__ import annotations
from src.config import SOLR_SELECT_URL, USER_AGENT, PDF_DSIDS, ADMIN_DORA_BASE
from typing import Any

import json
import re
import sys
import urllib.parse
import urllib.request


def _http_get(url: str, accept: str = "*/*") -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def fetch_institute_pids(
    institute: str,
    year_range: str = "",
    solr_url: str = SOLR_SELECT_URL,
    *,
    raise_errors: bool = False,
) -> list[dict[str, Any]]:
    institute = institute.strip().lower()
    clauses = [f"PID:{institute}\\:*"]
    
    if year_range:
        year_range = year_range.strip()
        exact_year = re.fullmatch(r"\d{4}", year_range)
        year_span = re.fullmatch(r"(\d{4})-(\d{4})", year_range)
        if exact_year:
            start_year = end_year = year_range
        elif year_span and int(year_span.group(1)) <= int(year_span.group(2)):
            start_year, end_year = year_span.groups()
        else:
            raise ValueError("year_range must be a year (2026) or a range (2020-2026)")
        clauses.append(
            "mods_originInfo_encoding_w3cdtf_keyDate_yes_dateIssued_dt:"
            f"[{start_year}-01-01T00:00:00Z TO {end_year}-12-31T23:59:59.999Z]"
        )

    query = " AND ".join(clauses)
    fields = ["PID", "fgs_label_s"]
    for dsid in PDF_DSIDS:
        fields.append(f"fedora_datastream_info_{dsid}_ID_mt")
        fields.append(f"fedora_datastream_version_{dsid}_LABEL_ms")

    params = {
        "q": query,
        "wt": "json",
        "rows": "50000",
        "fl": ",".join(fields),
    }
    url = f"{solr_url}?{urllib.parse.urlencode(params)}"
    
    print(f"Fetching PIDs from Solr for institute: {institute}...")
    try:
        payload = json.loads(_http_get(url, accept="application/json").decode("utf-8"))
        docs = payload.get("response", {}).get("docs", [])
        print(f"Received {len(docs)} records from Solr for {institute}.")
        return docs
    except Exception as exc:
        print(f"[!] Solr query error for {institute}: {exc}", file=sys.stderr)
        if raise_errors:
            raise RuntimeError(f"Solr query failed for {institute}") from exc
        return []


def datastream_url(pid: str, dsid: str) -> str:
    institute, _, _ = pid.partition(":")
    quoted = urllib.parse.quote(pid, safe=":")
    return f"{ADMIN_DORA_BASE}/{institute}/islandora/object/{quoted}/datastream/{dsid}/view"


def rels_int_url(pid: str) -> str:
    institute, _, _ = pid.partition(":")
    quoted = urllib.parse.quote(pid, safe=":")
    return f"{ADMIN_DORA_BASE}/{institute}/islandora/object/{quoted}/datastream/RELS-INT/view"


def fetch_stream_bytes(pid: str, dsid: str) -> bytes | None:
    try:
        url = datastream_url(pid, dsid)
        return _http_get(url)
    except Exception:
        return None
