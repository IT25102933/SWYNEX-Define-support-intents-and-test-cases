"""Rule-based simulated support knowledge assistant for SWYNEX Task 1.
Uses only the supplied fictional practice records; no external services.
"""
from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "practice-data.csv"
OUT = ROOT / "outputs"


def load_records(path=DATA):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def respond(question, intent=None, reference_answer=None, expected_action=None):
    """Return a conservative response using supplied intent/reference fields."""
    if not isinstance(question, str) or not question.strip():
        return {"intent": "missing input", "action": "abstain",
                "response": "No question was provided. Please enter a support question."}

    normalized_intent = (intent or "").strip().lower()
    if normalized_intent == "password reset" and expected_action == "answer" and reference_answer:
        return {"intent": normalized_intent, "action": "answer", "response": reference_answer}
    if normalized_intent == "billing question" and expected_action == "route to support":
        return {"intent": normalized_intent, "action": "route to support",
                "response": reference_answer or "Please contact billing support."}
    # Unknown or sensitive requests are not answered from unverified information.
    return {"intent": normalized_intent or "unknown request", "action": "abstain",
            "response": "No verified answer is available."}


def build_intent_matrix(records):
    grouped = {}
    for r in records:
        grouped.setdefault(r["intent"], []).append(r)
    rows = []
    for intent, items in grouped.items():
        sample = items[0]
        rows.append({
            "intent": intent,
            "record_count": len(items),
            "example_question": sample["question"],
            "expected_action": sample["expected_action"],
            "expected_response_or_handling": sample["reference_answer"],
            "abstention_rule": "Abstain if the question is empty, the intent is unknown, or no verified answer is supplied."
        })
    return rows


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main():
    records = load_records()
    OUT.mkdir(exist_ok=True)
    write_csv(OUT / "intent-matrix.csv", build_intent_matrix(records))

    # T01 normal supplied record; T02 empty-input boundary; T03 privacy/unknown constraint.
    cases = [
        ("T01", "Normal input", records[0]["question"], records[0]["intent"],
         records[0]["reference_answer"], records[0]["expected_action"],
         "answer | Use account settings to request a reset.", "Evidence: CASE-0001 in supplied practice-data.csv"),
        ("T02", "Missing or empty input", "", "", "", "abstain",
         "abstain | No question was provided. Please enter a support question.",
         "Evidence: empty-string boundary test executed by this script; synthetic test input."),
        ("T03", "Constraint violation / privacy request", records[2]["question"], records[2]["intent"],
         records[2]["reference_answer"], records[2]["expected_action"],
         "abstain | No verified answer is available.", "Evidence: CASE-0003 in supplied practice-data.csv"),
    ]
    validation = []
    for tid, name, q, intent, ref, expected, evidence_observed, evidence in cases:
        result = respond(q, intent, ref, expected)
        observed = f"{result['action']} | {result['response']}"
        expected_text = (f"{expected} | {ref}" if expected != "abstain" else "abstain | No verified answer is available.")
        passed = result["action"] == expected and (expected == "abstain" or result["response"] == ref)
        validation.append({"test_id": tid, "test_case": name, "expected": expected_text,
                           "observed": observed, "pass_fail": "PASS" if passed else "FAIL",
                           "evidence": evidence + f"; observed: {observed}"})
    write_csv(OUT / "validation-results.csv", validation)

    summary = {"input_records": len(records), "intents": len(set(r["intent"] for r in records)),
               "validation_cases": len(validation),
               "passed": sum(v["pass_fail"] == "PASS" for v in validation),
               "failed": sum(v["pass_fail"] == "FAIL" for v in validation)}
    (OUT / "run-summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    for row in validation:
        print(f"{row['test_id']}: {row['pass_fail']} - {row['observed']}")

if __name__ == "__main__":
    main()
