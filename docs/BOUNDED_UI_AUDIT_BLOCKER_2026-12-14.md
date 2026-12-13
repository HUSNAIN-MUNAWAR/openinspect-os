# Bounded UI audit blocker — 2026-12-14

## Scope

This note records the bounded frontend attempt for `openinspect-os-live` only. It is not a browser audit and does not assign a UI score.

## Exact install result

- Environment: Node `v24.18.0`, npm `11.16.0`, Windows PowerShell.
- Working directory: `apps/web`.
- Command: `npm ci --ignore-scripts --no-audit --fund=false --prefer-offline`.
- The command produced no stdout/stderr and did not complete after three 30-second waits (90 seconds total). It was interrupted.
- After cleanup, `apps/web/node_modules` existed, but both `apps/web/node_modules/.bin/next` and `apps/web/node_modules/.bin/tsc` were absent.
- No matching npm/install/mypy processes remained after cleanup.

## Consequence

The Next.js server, TypeScript check, production build, and Chromium desktop/mobile inspection could not be run truthfully in this wave. No browser screenshots or UI score were created or claimed.

## Checks completed in this wave

- `py -3.12 -m pytest -q`: **PASS — 18 tests**.
- `ruff check .`: **PASS**.
- `ruff format --check .`: **PASS — 62 files already formatted**.
- `py -3.12 -m compileall -q services apps packages scripts`: **PASS**.
- `apps/web`: `npm test`: **PASS — 1 navigation test**.

The dependency tree must complete successfully in a future bounded attempt before frontend type/build or browser evidence can be qualified.

## Follow-up source fix

- The offline fallback in `apps/web/app/reports/page.tsx` previously rendered `#` as a report download URL. That made the visible **Open report** action navigate to an invalid API URL whenever the API was unavailable.
- The fallback now carries `download_url: null` and renders a non-actionable **Unavailable offline** state. Persisted API reports still render the real `/reports/{id}/download` link returned by the backend.
- `apps/web/app/globals.css` adds the disabled-state styling only; no report, model or screenshot claim was added.
- Verification: `npm --prefix apps/web test` **PASS — 1 test**; dependency-free source contract check **PASS**; `git diff --check` **PASS**.
- `npm --prefix apps/web run typecheck` remains **BLOCKED — `tsc` is not recognized** because the bounded dependency install did not complete. No browser inspection, production build, or UI score is claimed.
