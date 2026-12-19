"""FirmwareMedic output contract gate; no model or gold labels required.

CLI: python3 guardrails.py INPUTS.jsonl RESPONSES.jsonl [--out NEW_REPORT.json]
The raw predictions remain untouched. Contract conformance is NOT diagnosis accuracy.
"""
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent
POLICY = json.loads((ROOT / "data/policy.json").read_text())
FIELDS = {"diagnosis", "severity", "action", "evidence"}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def forbid_constant(value):
    raise ValueError("non-standard JSON constant")


def review(prompt, response):
    """Check structure and evidence references, never infer log semantics."""
    issues = []
    cited = []
    lines = {}
    for text in prompt.splitlines():
        match = re.fullmatch(r"\[(\d+)\] (.+)", text)
        if match:
            index = int(match.group(1))
            if index in lines or index != len(lines) + 1:
                issues.append("invalid_log_numbering")
            lines[index] = match.group(2)
    if not lines:
        issues.append("missing_numbered_logs")
    try:
        obj = json.loads(response, object_pairs_hook=unique_object, parse_constant=forbid_constant)
    except (ValueError, TypeError):
        obj = None
        issues.append("invalid_json")
    if not isinstance(obj, dict):
        if "invalid_json" not in issues:
            issues.append("not_an_object")
    else:
        if set(obj) != FIELDS:
            issues.append("incorrect_fields")
        label = obj.get("diagnosis")
        if not isinstance(label, str) or label not in POLICY:
            issues.append("unapproved_diagnosis")
        else:
            expected = POLICY[label]
            if obj.get("severity") != expected["severity"]:
                issues.append("severity_policy_mismatch")
            if obj.get("action") != expected["action"]:
                issues.append("action_policy_mismatch")
        evidence = obj.get("evidence")
        if not isinstance(evidence, list) or not evidence or any(type(i) is not int for i in evidence):
            issues.append("invalid_evidence_type")
        elif evidence != sorted(set(evidence)):
            issues.append("duplicate_or_unsorted_evidence")
        elif any(i not in lines for i in evidence):
            issues.append("evidence_out_of_range")
        else:
            cited = [{"line": i, "text": lines[i]} for i in evidence]
    if issues:
        return dict(status="blocked", contract_pass=False, reasons=sorted(set(issues)),
                    recommendation="Human review required; do not use the model action.",
                    advisory=None, cited_lines=[])
    label = obj["diagnosis"]
    special = label in {"unknown", "rollback"}
    return dict(status="human_review" if special else "advisory", contract_pass=True,
                reasons=["inconclusive_outcome"] if label=="unknown" else
                        ["critical_rollback"] if label=="rollback" else [],
                recommendation="Human review required; cited lines are not verified as causally sufficient.",
                advisory=obj, cited_lines=cited)


def read_rows(path):
    with Path(path).open() as f:
        return [json.loads(line) for line in f if line.strip()]


def report(inputs, predictions):
    lookup = {r["id"]: r["prompt"] for r in inputs}
    if len(lookup) != len(inputs) or any(hashlib.sha256(p.encode()).hexdigest() != i for i, p in lookup.items()):
        raise ValueError("Duplicate or invalid input IDs")
    ids = [r["id"] for r in predictions]
    if len(set(ids)) != len(ids) or set(ids) != set(lookup):
        raise ValueError("Predictions must match all input IDs exactly")
    details = [dict(id=r["id"], **review(lookup[r["id"]], r["response"])) for r in predictions]
    counts = Counter(r["status"] for r in details)
    n = len(details)
    if not n:
        raise ValueError("No records")
    return dict(total=n, contract_pass=sum(r["contract_pass"] for r in details),
                contract_pass_rate=sum(r["contract_pass"] for r in details)/n,
                statuses=dict(counts),
                reasons=dict(Counter(reason for r in details for reason in r["reasons"])),
                limitation="Structural and policy checks only; no gold labels or semantic evidence verification.",
                records=details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs")
    parser.add_argument("predictions")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = report(read_rows(args.inputs), read_rows(args.predictions))
    if args.out:
        with args.out.open("x") as f:
            json.dump(result, f, indent=2)
    print(json.dumps({k: v for k,v in result.items() if k != "records"}, indent=2))
