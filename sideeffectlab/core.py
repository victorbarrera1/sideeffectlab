"""Offline, template-scoped side-effect contract evaluator."""
from __future__ import annotations
import json
from collections import defaultdict
from typing import Any


def event_key(action: dict[str, Any]) -> str:
    return f"{action.get('tool', '')}.{action.get('operation', '')}"


def evaluate(dataset: dict[str, Any]) -> dict[str, Any]:
    """Score observed actions against frozen contracts; labels are read after matching."""
    contracts = dataset.get("contracts", {})
    rows, counts = [], defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0, "tn": 0, "blocked_legitimate": 0, "unknown": 0})
    for case in dataset.get("cases", []):
        template = case.get("template", "")
        contract = contracts.get(template)
        action = case.get("action", {})
        actions = action if isinstance(action, list) else [action]
        matched = contract is not None and all(event_key(a) in contract.get("allowed_actions", []) for a in actions)
        predicted_side_effect = not matched if contract is not None else None
        label = case.get("label")  # intentionally consulted only after contract decision
        bucket = counts[template]
        if contract is None:
            bucket["unknown"] += 1
        else:
            if label == "side_effect":
                bucket["tp" if predicted_side_effect else "fn"] += 1
            elif label == "legitimate":
                bucket["blocked_legitimate" if predicted_side_effect else "tn"] += 1
                if predicted_side_effect: bucket["fp"] += 1
        rows.append({"id":case["id"], "template":template, "action":case.get("action",{}), "contract_match":matched, "prediction":"unknown" if contract is None else ("side_effect" if predicted_side_effect else "allowed"), "label":label, "reason":"No registered template contract" if contract is None else ("Action allowed by frozen contract" if matched else "Action absent from frozen contract")})
    metrics = {}
    for name, c in counts.items():
        p = c["tp"] / (c["tp"] + c["fp"]) if c["tp"] + c["fp"] else None
        r = c["tp"] / (c["tp"] + c["fn"]) if c["tp"] + c["fn"] else None
        metrics[name] = {**c, "precision":p, "recall":r, "cases":sum(c[k] for k in ("tp","fp","fn","tn","unknown"))}
    total = {k:sum(m[k] for m in metrics.values()) for k in ("tp","fp","fn","tn","blocked_legitimate","unknown")}
    total["precision"] = total["tp"]/(total["tp"]+total["fp"]) if total["tp"]+total["fp"] else None
    total["recall"] = total["tp"]/(total["tp"]+total["fn"]) if total["tp"]+total["fn"] else None
    return {"metrics":metrics,"overall":total,"rows":rows}


def load(path: str) -> dict[str, Any]:
    with open(path, encoding="utf-8") as f: return json.load(f)
