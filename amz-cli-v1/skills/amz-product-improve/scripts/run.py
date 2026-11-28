#!/usr/bin/env python3
"""Run the Market business method for an explicit Product sample, or select competitors from a keyword."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from amz import Code, registry
from amz.schemas.entity_ref import EntityRef, product_ref


def _selection_view(data: dict[str, Any]) -> dict[str, Any]:
    keep = ("asin", "brand", "class_value", "roles", "reasons", "price_usd", "monthly_units", "rating", "count_review")
    return {"selected": [{k: item.get(k) for k in keep} for item in data["selected"]],
            "listing_only": [{k: item.get(k) for k in keep} for item in data["listing_only"]],
            "groups": [{k: g[k] for k in ("kind", "class_value", "asins", "skipped")} for g in data["groups"]],
            "coverage": data["coverage"], "dropped": data["dropped"], "rules": data["rules"]}


def run_keyword(term: str, marketplace: str = "US") -> dict[str, Any]:
    """Only a keyword: show the representative selection, then let Market analyse it by class group."""
    identity = {"term": term, "marketplace": marketplace, "category": ""}
    chosen = registry.invoke("entity.market.select_competitors", identity)
    if chosen.code != Code.OK:
        return {"status": "FAILED", "failures": [chosen.model_dump(mode="json")]}
    selection = _selection_view(chosen.data)
    result = registry.invoke("entity.market.proposals", identity)
    if result.code != Code.OK:
        return {"status": "INSUFFICIENT_EVIDENCE" if result.code == Code.ERROR_MISSING_FIELDS else "FAILED",
                "selection": selection, "failures": [result.model_dump(mode="json")]}
    data = result.data
    failures = [source for source in data["evidence"].get("sources", []) if source.get("state", "ready") != "ready"]
    return {"status": "PARTIAL" if failures else "OK", "selection": selection,
            "success_factors": data["success_factors"], "market_gap": data["market_gap"],
            "proposals": data["micro_renovation_proposals"], "groups": data.get("groups", []),
            "evidence": data["evidence"], "failures": failures}


def run(asins: list[str], term: str | None = None, marketplace: str = "US") -> dict[str, Any]:
    if not asins and term:
        return run_keyword(term, marketplace)
    refs = list(dict.fromkeys(product_ref(marketplace, asin) for asin in asins))
    if len(refs) < 3:
        return {"status": "INSUFFICIENT_FOR_MARKET_AGGREGATION", "message": "至少需要 3 个不同商品；Entity 还会检查有效评论证据", "failures": []}
    identity = {"term": term, "marketplace": marketplace, "category": ""}
    if not term:
        result = registry.invoke("entity.product.primary_keyword_ref", refs[0].identity)
        if result.code != Code.OK:
            return {"status": "FAILED", "failures": [result.model_dump(mode="json")]}
        identity = EntityRef.model_validate(result.data).identity
    result = registry.invoke("entity.market.proposals", {
        **identity, "sample_refs": [ref.model_dump(mode="json") for ref in refs],
    })
    if result.code != Code.OK:
        return {"status": "INSUFFICIENT_EVIDENCE" if result.code == Code.ERROR_MISSING_FIELDS else "FAILED",
                "requested_asins": [ref.identity["asin"] for ref in refs],
                "failures": [result.model_dump(mode="json")]}
    data = result.data
    failures = [source for source in data["evidence"].get("sources", []) if source.get("state", "ready") != "ready"]
    return {"status": "PARTIAL" if failures else "OK", "requested_asins": [ref.identity["asin"] for ref in refs],
            "success_factors": data["success_factors"], "market_gap": data["market_gap"],
            "proposals": data["micro_renovation_proposals"], "evidence": data["evidence"], "failures": failures}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asins", nargs="*", help="Three to twenty Amazon ASINs; omit with --term to select competitors automatically")
    parser.add_argument("--term", help="Explicit market keyword; otherwise use the first Product's primary keyword")
    parser.add_argument("--marketplace", default="US")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if not args.asins and not args.term:
        parser.error("provide ASINs or --term")
    report = run(args.asins, term=args.term, marketplace=args.marketplace)
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        args.out.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0 if report["status"] == "OK" else 2


if __name__ == "__main__":
    raise SystemExit(main())
