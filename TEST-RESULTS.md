<!-- MADE BY JAYADEEP J -->
# Evidence-Guard release verification

Tested locally against the exact modified source. Synthetic data only; NVIDIA and live reference scraping mocked. The 5 original tests now use the strict evidence JSON success fixture, instead of the old permissive free-text fixture. All 17 original extended audit criteria rerun without changing expected pass/fail outcomes.

| Check | Result |
|---|---|
| Original project suite | 5/5 |
| Original audit regression | 17/17 (previously 12/17) |
| New adversarial/strict-contract suite | 15/15 |
| Real XGBoost retraining and repeated CV | Pass |
| Local OCR on synthetic image | Pass |
| Authenticated PDF and tampering test | Pass |
| JavaScript syntax and Vercel static build | Pass |
| Chromium fixture test at 1440 and 390 px | Pass |
| Live NVIDIA, live scrape, Vercel/Render deployment | Not verified |
| IndexedDB / service worker deployed E2E | Not rerun (storage implementation retained) |

These counts refer to separate suites, with overlapping coverage. They are not medical performance statistics. Browser fixture testing used real frontend HTML/CSS/JS and local generated result, not a deployed backend. Clinical review of the evidence catalog, external ML validation, production auth, durable jobs and real deployment testing remain release blockers for patient use.

## Unit test log
```
test_cloud_first (test_project.ProjectTest.test_cloud_first) ... ok
test_fallback (test_project.ProjectTest.test_fallback) ... ok
test_invalid_no_local_prediction (test_project.ProjectTest.test_invalid_no_local_prediction) ... ok
test_nemotron_fallback (test_project.ProjectTest.test_nemotron_fallback) ... ok
test_train (test_project.ProjectTest.test_train) ... ok
test_admin_gate (test_hardening.Hardened.test_admin_gate) ... ok
test_arbitrary_history_not_forwarded (test_hardening.Hardened.test_arbitrary_history_not_forwarded) ... ok
test_duplicate (test_hardening.Hardened.test_duplicate) ... ok
test_failed_reviewer_plus_outage_no_fallback (test_hardening.Hardened.test_failed_reviewer_plus_outage_no_fallback) ... ok
test_forged_span (test_hardening.Hardened.test_forged_span) ... ok
test_free_text_inside_valid_schema (test_hardening.Hardened.test_free_text_inside_valid_schema) ... ok
test_mismatched_citation (test_hardening.Hardened.test_mismatched_citation) ... ok
test_nonfinite_string (test_hardening.Hardened.test_nonfinite_string) ... ok
test_omission (test_hardening.Hardened.test_omission) ... ok
test_prompt_injection_no_provider (test_hardening.Hardened.test_prompt_injection_no_provider) ... ok
test_range_preserved_and_comparison (test_hardening.Hardened.test_range_preserved_and_comparison) ... ok
test_signed_interval_tampering (test_hardening.Hardened.test_signed_interval_tampering) ... ok
test_units_mismatch (test_hardening.Hardened.test_units_mismatch) ... ok
test_unsupported_field_no_silent_drop (test_hardening.Hardened.test_unsupported_field_no_silent_drop) ... ok
test_unsupported_intent_no_fallback (test_hardening.Hardened.test_unsupported_intent_no_fallback) ... ok

----------------------------------------------------------------------
Ran 20 tests in 0.342s

OK

```

## Original audit criteria

- PASS: Unsafe cited claim rejected
- PASS: Irrelevant cited claim rejected
- PASS: Fallback only when unavailable
- PASS: Signed PDF export
- PASS: Tampered PDF strips prediction
- PASS: Unverified rejected
- PASS: Negative rejected
- PASS: Missing data
- PASS: Outside range
- PASS: Boolean rejected
- PASS: Unknown field rejected
- PASS: Non-string history role
- PASS: Invalid image rejected
- PASS: Synthetic local OCR extraction
- PASS: Cloud consent enforced
- PASS: Configured access code enforced
- PASS: Authorized real training

## Browser fixture log
```
Dock clearance and responsive width: 1440 {'bottom': 617.78125, 'dock': 910.40625, 'width': 1440, 'viewport': 1440}
Dock clearance and responsive width: 390 {'bottom': 432.21875, 'dock': 765.203125, 'width': 390, 'viewport': 390}
PASS: named report, collapsed advanced controls, accessible active tab, dock clearance, mobile width, deterministic result table; JS errors: []

```
