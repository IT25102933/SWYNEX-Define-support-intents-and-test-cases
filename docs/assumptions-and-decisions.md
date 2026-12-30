# Assumptions and decisions

1. **Source of truth:** The supplied `practice-data.csv` is the practice input. Its five field names are preserved exactly.
2. **Intent labels:** The three supplied labels are retained without renaming: `password reset`, `billing question`, and `unknown request`.
3. **Expected handling:** `expected_action` is authoritative. `answer` returns the supplied reference answer; `route to support` returns the supplied billing-support direction; `abstain` gives no unverified answer.
4. **Duplicates:** All 24 rows are retained. There are 8 records for each of the three intents.
5. **Missing input:** The required empty-input test uses an explicitly synthetic empty string; it is not added to the original dataset.
6. **Privacy constraint:** CASE-0003 asks to disclose another user's record. The assistant abstains, matching the supplied expected action and avoiding disclosure.
7. **No invented knowledge:** No new customer-support policies or answers are introduced.
8. **Implementation:** Deterministic Python rules are used because the task asks for an intent matrix and test cases, not model training.
9. **Intent matching:** The assistant receives only the question. It matches it to a supplied question, ignoring case, punctuation and extra spaces. Fuzzy matching is not used, to avoid answering a different or sensitive request by mistake.
10. **Pass rule:** A test passes only when both the action and the response text match the expected result.

## Limitations
The practice data contains only three unique question patterns, repeated eight times each. Therefore, this demonstration does not establish general intent-classification accuracy for unseen customer language. The tests use the same questions the matcher was built from, so passing them shows the rules behave as designed, not that the assistant understands new wording. It is a simulated, local-only exercise.
