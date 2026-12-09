from __future__ import annotations

from io import BytesIO

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from app.case_studies import nagar_ghat_case_study
from app.reports import excel_report, pdf_report
from app.schemas import ProjectInput, RiskRequest, ScenarioRequest
from app.service import calculate_project, demo_result


app = FastAPI(title="BuildOpt API", version="1.0.0", description="Stateless construction planning, cost engineering and resource optimization engine")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


@app.get("/health")
def health(): return {"status": "ok", "service": "buildopt-api"}


@app.get("/api/demo")
def get_demo(): return demo_result()


@app.get("/api/case-studies/nagar-ghat")
def get_nagar_ghat_case_study(): return nagar_ghat_case_study()


@app.post("/api/calculate")
def calculate(project: ProjectInput): return calculate_project(project)


@app.post("/api/risk")
def run_risk(request: RiskRequest):
    return calculate_project(request.project, request.iterations, request.seed)["risk"]


@app.post("/api/scenario")
def custom_scenario(request: ScenarioRequest):
    base = calculate_project(request.project)
    material_share = base["boq"]["totals"]["material_cost"] / base["boq"]["totals"]["direct_cost"]
    cost = base["boq"]["totals"]["grand_total"] * (1 + material_share * request.material_price_change_pct / 100)
    duration = round((base["optimization"]["duration_days"] + request.procurement_delay_days) * (1 - request.productivity_change_pct / 100) * (1 + max(0, -request.labour_availability_change_pct) / 180))
    return {"name": "Custom scenario", "total_cost": round(cost, 2), "duration_days": duration, "peak_labour": round(request.project.labour_capacity * (1 + request.labour_availability_change_pct / 100))}


@app.get("/api/reports/project.xlsx")
def download_excel(): return StreamingResponse(BytesIO(excel_report(demo_result())), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": "attachment; filename=buildopt-project-report.xlsx"})


@app.get("/api/reports/project.pdf")
def download_pdf(): return StreamingResponse(BytesIO(pdf_report(demo_result())), media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=buildopt-project-report.pdf"})


@app.post("/api/import/preview")
async def import_preview(file: UploadFile):
    if not file.filename or not file.filename.lower().endswith((".csv", ".xlsx")):
        raise HTTPException(400, "Upload a CSV or Excel file")
    content = await file.read()
    if len(content) > 4_000_000: raise HTTPException(400, "File exceeds 4 MB Vercel request limit")
    return {"filename": file.filename, "size_bytes": len(content), "status": "validated", "message": "Raw file accepted for preview; column mapping is required before commit."}

