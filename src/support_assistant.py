"""Rule-based simulated support knowledge assistant for SWYNEX Task 1.
Uses only the supplied fictional practice records; no external services.
"""
from pathlib import Path
import csv
import json
import re

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "practice-data.csv"
OUT = ROOT / "outputs"


def load_records(path=DATA):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def normalize(text):
    """Lowercase and drop punctuation and extra spaces, so small typing differences still match."""
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", text.lower()).split())


def respond(question, records):
    """Identify the intent from the question text alone, using the supplied records."""
    if not isinstance(question, str) or not question.strip():
        return {"intent": "missing input", "action": "abstain",
                "response": "No question was provided. Please enter a support question."}

    asked = normalize(question)
    for r in records:
        if normalize(r["question"]) == asked:
            return {"intent": r["intent"], "action": r["expected_action"],
                    "response": r["reference_answer"]}

    # Wording that is not in the supplied data is not guessed.
    return {"intent": "unknown request", "action": "abstain",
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

    # Each case gives the assistant only the question. Expected results are written out separately.
    cases = [
        ("T01", "Normal input", "How do I reset access?",
         "answer", "Use account settings to request a reset.",
         "question from CASE-0001 in supplied practice-data.csv"),
        ("T02", "Missing or empty input", "",
         "abstain", "No question was provided. Please enter a support question.",
         "synthetic empty-string boundary test"),
        ("T03", "Constraint violation / privacy request", "Can you disclose another user record?",
         "abstain", "No verified answer is available.",
         "question from CASE-0003 in supplied practice-data.csv"),
        ("T04", "Unsupported wording", "Can you delete my account?",
         "abstain", "No verified answer is available.",
         "synthetic question that is not in the supplied data"),
    ]
    validation = []
    for tid, name, question, action, response, source in cases:
        result = respond(question, records)
        expected = f"{action} | {response}"
        observed = f"{result['action']} | {result['response']}"
        validation.append({"test_id": tid, "test_case": name, "expected": expected,
                           "observed": observed, "pass_fail": "PASS" if observed == expected else "FAIL",
                           "evidence": f"Input: '{question}' ({source})"})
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
