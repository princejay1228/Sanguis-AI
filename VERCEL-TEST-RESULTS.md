<!-- MADE BY JAYADEEP J -->
# Vercel-only conversion — local verification

| Test | Result |
|---|---|
| Existing safety and project unit tests | 20/20 passed |
| Extended original audit regression (desktop/local mode) | 17/17 passed |
| New serverless subprocess test cases | 2/2 passed |
| Serverless root and same-origin static/API routing | Passed using FastAPI TestClient |
| Required hosted secrets, access/admin restrictions | Passed |
| Vercel upload request budget, local OCR disabled | Passed |
| Serverless real retraining evaluation, immutable active fallback | Passed |
| Cloud unavailable → eligible trained fallback → signed PDF | Passed (mocked scraping, no live cloud) |
| Chromium frontend fixture at desktop and mobile sizes | Passed |
| JavaScript syntax and legacy build script | Passed |
| Fresh CPU-only wheel installation | Not verified; package unavailable in sandbox package index |
| Actual Vercel build, live NVIDIA, live scraping | Not verified |

Local tests ran with Python 3.13.5 and the already installed XGBoost 3.1.3 distribution, not the new CPU-only wheel. The CPU wheel exists on public PyPI. The actual serverless deployment, CDN static promotion, real provider requests, browser image compression, and full IndexedDB/service-worker lifecycle have not been verified. Test counts overlap in coverage and do not represent clinical accuracy.

Run: `python -m unittest -v test_project test_hardening test_serverless`; `python audit_regression.py`; `node --check static/app.js`; `python test_browser.py` (requires installed Chromium). Use requirements-test.txt for local test dependencies and Tesseract executable for the desktop OCR regression. TEST-RESULTS.md documents the previous Evidence-Guard baseline.
