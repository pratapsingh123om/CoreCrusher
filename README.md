# BuildOpt

BuildOpt is a production-oriented portfolio prototype for construction quantity estimation, cost engineering, CPM scheduling, resource optimization, Monte Carlo risk analysis and earned value management. The bundled case study is a **synthetic, reproducible G+4 RCC residential building**; it is not a structural design certificate, government rate schedule or record of a completed commercial project.

## What is calculated

- Parametric RCC and architectural quantities with displayed formulas, units and opening deductions.
- BOQ rate analysis with material/labour/equipment splits and single-basis mark-ups.
- Finish-to-start CPM using cycle detection, topological ordering, forward/backward passes, float and critical-path calculations.
- Resource-constrained scheduling with Google OR-Tools CP-SAT cumulative labour and equipment constraints.
- Seeded Monte Carlo cost/schedule risk with CPM recalculated per trial, percentiles, probabilities and sensitivity.
- PV, EV, AC, CPI, SPI and CPI-based EAC forecasts with denominator-safe calculations.
- Cash flow, scenario comparisons and traceable rule-based management recommendations.
- Excel and PDF reports generated from the same calculation payload used by the UI.
- A versioned Nagar Ghat bridge evidence replay based on a published CAG audit, with visible arithmetic, release gates and a stable calculation fingerprint across repeated executions.

## Architecture

- `frontend/` is a Vite/React static application served from Vercel's CDN.
- Vercel Services deploys `frontend/` and `backend/` together behind one domain.
- `backend/app/engines/` contains the independently testable engineering engines.
- The API is stateless: every calculation request includes its complete project configuration.
- Project inputs remain in the browser until exported or submitted again. No Docker or database is required.

## Deploy to Vercel

Import this GitHub repository into Vercel with the repository root selected. The tracked `vercel.json` defines a Vite web service and a FastAPI service, routing `/api/*` to Python and all other requests to the frontend. `backend/.python-version` pins Python 3.12.

The production UI calls same-origin `/api/*` routes. No environment variables are required for the standard deployment.

## Run locally

Backend:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
```

Frontend (a second terminal):

```powershell
cd frontend
npm install
npm run dev
```

Vite proxies `/api/*` to the local FastAPI server on port 8000. Open <http://localhost:5173>; OpenAPI documentation is available locally at <http://localhost:8000/docs>.

## Verification

```powershell
cd backend
.venv\Scripts\python -m pytest -q
cd ..\frontend
npm test
npm run build
```

## Repository map

```text
backend/app/engines/   Independent estimation, costing, CPM, CP-SAT, risk and controls engines
backend/app/main.py    Stateless FastAPI endpoints, imports and report downloads
backend/tests/         Calculation and API tests
frontend/src/          React/TypeScript enterprise dashboard
frontend/tests/        Playwright smoke test
vercel.json            Vercel Services and same-origin routing configuration
.github/workflows/     Backend and frontend CI
```

## Model boundaries

- Geometry and rates are demonstration assumptions documented beside the calculations.
- Reinforcement uses preliminary element-level steel intensities, not structural design.
- CP-SAT optimizes the generated activity network under cumulative resource limits; CPM is reported as an unconstrained lower bound.
- Monte Carlo inputs are independent triangular distributions. Resource optimization is held fixed while CPM is recomputed per iteration.
- Risk probabilities are conditional on model assumptions, not guaranteed real-world outcomes.
- SPI is not translated directly into calendar delay.
- The Nagar Ghat benchmark validates deterministic project-control behavior. It does not perform bridge structural or hydrology design and does not claim that the published overrun would certainly have been avoided.

