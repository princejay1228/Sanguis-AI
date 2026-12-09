<!-- MADE BY JAYADEEP J -->
# SANGUIS AI — Deploy to Vercel alone
One Vercel project serves both the interface and FastAPI API. NVIDIA remains the external inference provider; no Render service or BACKEND_ORIGIN is required.

## 1. Update the GitHub repository
Extract the ZIP into the repository root, replacing old files (including hidden `.python-version` and `.env.example`). Remove old `render.yaml` if present. Do not upload `.env`, personal reports, or credentials. Commit and push the files to main. The ZIP is the entire project, not an incremental patch.

## 2. Configure the Vercel project
Import the updated repository or open its existing project. Under Settings > Build and Deployment (or Build & Development Settings), choose FastAPI, root directory `./`. Turn OFF previous overrides for Build Command (`node build.mjs`), Install Command (`echo Static frontend`), and Output Directory (`dist`). Use framework defaults; do not choose Other or specify dist. The native entry point is `app.py`; Python 3.13 is specified in `.python-version`. The compatibility `build.mjs` is not needed. Enable Fluid Compute and use the Hobby-compatible function duration configured in vercel.json.

## 3. Environment variables
In Settings > Environment Variables, set the following for Production and for Preview if using preview deployments. Never put these values in static/config.js or commit them.

| Name | Value |
|---|---|
| NVIDIA_API_KEY | Fresh, rotated NVIDIA key |
| SANGUIS_ACCESS_CODE | Random private string, 16+ characters |
| SANGUIS_ADMIN_CODE | Different random private string, 16+ characters |
| SANGUIS_SIGNING_SECRET | Stable random secret, 32+ characters |
| SANGUIS_HOSTED | true |

Use a password manager to generate the codes. The signing secret must remain stable across deployments to validate previously signed PDF results. Vercel mode enforces hosted safeguards automatically. Remove old BACKEND_ORIGIN and FRONTEND_ORIGINS variables; neither is needed. Optional model overrides are documented in `.env.example`.

## 4. Redeploy
Deploy the new main commit (disable the old build cache if diagnosing dependency failures). Check the deployment's `/api/status`: expect serverless=true, local_ocr=false, and nvidia=true when a key is configured. Then open `/` and test only synthetic/de-identified values. Use the private access code when prompted; only use the admin code for training or manual reference refresh. Try image extraction, named reports, + attachment, evidence review, fallback, PDF and archive save/delete.

## Serverless behavior
- Same-origin `/api/*` routes, no backend URL or cross-origin setup. Frontend files served by FastAPI or Vercel static promotion.
- CPU-only `xgboost-cpu==3.1.3` replaces the GPU package. Existing saved trained model is unchanged. A fresh dependency install and actual Vercel bundle size were not verified in the development sandbox.
- Live training performs real public-dataset evaluation but does not replace the immutable deployed model. To update the fallback persistently, run train.py locally and commit its new model artifacts.
- Scraper writes public cache to `/tmp` only. Cache and per-process quotas are best-effort and not shared across instances. No user data is written there. IndexedDB remains unchanged and origin-specific.
- Images above the 3 MB binary transport budget are compressed in the browser, with an 8 MiB original limit. Oversized images are rejected if compression cannot meet the limit. Verify all extracted values against the original report. Local Tesseract is desktop-only; use configured Qwen/alternative vision or manual input on Vercel.
- The NVIDIA inference request budget and Evidence Guard remain intact. Availability, latency, rate limits and provider model access can still cause abstention. Use only de-identified data with explicit consent.
- Keep Vercel URLs private for synthetic demonstration. Shared access codes and process-wide quotas are not production authentication or clinical compliance. Clinical validation pending.

## Troubleshooting
- Old BACKEND_ORIGIN error or echo Static frontend: check latest Git commit and remove old build/install/output overrides.
- Startup failure: check all three private secrets and minimum lengths, and that access/admin codes differ.
- Dependency or function bundle failure: confirm CPU-only XGBoost and Python 3.13; inspect Vercel build logs. The Vercel CLI and live hosted build were not available during local testing.
- NVIDIA configured does not mean live model access was confirmed. Test with synthetic input; if unavailable, the existing cloud alternatives or limited local fallback are attempted.

Official documentation: https://vercel.com/docs/frameworks/backend/fastapi and https://vercel.com/docs/functions/runtimes/python.
