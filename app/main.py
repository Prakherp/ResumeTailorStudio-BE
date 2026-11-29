from __future__ import annotations

import base64
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, Response

from .ats_checker import evaluate_ats
from .models import (
    AtsCheckRequest,
    AtsCheckResponse,
    RenderPdfResponse,
    ResumeData,
    VariantCreateRequest,
    VariantDocument,
    VariantSummary,
    VariantUpdateRequest,
)
from .renderer import pdf_renderer, render_resume_html
from .storage import (
    create_variant,
    delete_variant,
    ensure_storage,
    get_variant,
    list_variants,
    load_master,
    reset_master_to_seed,
    save_master,
    update_variant,
)
from dotenv import load_dotenv
import os

load_dotenv()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    ensure_storage()
    await pdf_renderer.startup()
    try:
        yield
    finally:
        await pdf_renderer.shutdown()


app = FastAPI(title="Resume Tailoring Studio API", version="1.0.0", lifespan=lifespan)

frontend_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv("FRONTEND_URL", "http://localhost:5173").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=frontend_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/master", response_model=ResumeData)
async def api_get_master():
    return load_master()


@app.put("/api/master", response_model=ResumeData)
async def api_save_master(resume: ResumeData):
    return save_master(resume)


@app.post("/api/master/reset", response_model=ResumeData)
async def api_reset_master():
    return reset_master_to_seed()


@app.get("/api/variants", response_model=List[VariantSummary])
async def api_list_variants():
    return list_variants()


@app.post("/api/variants", response_model=VariantDocument)
async def api_create_variant(req: VariantCreateRequest):
    return create_variant(req)


@app.get("/api/variants/{variant_id}", response_model=VariantDocument)
async def api_get_variant(variant_id: str):
    doc = get_variant(variant_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Variant not found")
    return doc


@app.put("/api/variants/{variant_id}", response_model=VariantDocument)
async def api_update_variant(variant_id: str, req: VariantUpdateRequest):
    doc = update_variant(variant_id, req)
    if doc is None:
        raise HTTPException(status_code=404, detail="Variant not found")
    return doc


@app.delete("/api/variants/{variant_id}")
async def api_delete_variant(variant_id: str):
    deleted = delete_variant(variant_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Variant not found")
    return {"deleted": True, "id": variant_id}


@app.post("/api/render/html", response_class=HTMLResponse)
async def api_render_html(resume: ResumeData, guide: bool = Query(default=True)):
    html_str = render_resume_html(resume, show_page_guide=guide)
    return HTMLResponse(content=html_str)


@app.post("/api/render/pdf")
async def api_render_pdf(
    resume: ResumeData,
    download: bool = Query(default=False),
    filename: str = Query(default="Prakher_Pandey_Resume.pdf"),
):
    pdf_bytes, metrics = await pdf_renderer.render_pdf(resume)
    if download:
        safe_name = "".join(c for c in filename if c.isalnum() or c in "._- ").strip() or "Resume.pdf"
        if not safe_name.lower().endswith(".pdf"):
            safe_name += ".pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}"'},
        )
    return RenderPdfResponse(
        metrics=metrics,
        pdf_base64=base64.b64encode(pdf_bytes).decode("ascii"),
    )


@app.post("/api/ats/check", response_model=AtsCheckResponse)
async def api_ats_check(req: AtsCheckRequest):
    _, metrics = await pdf_renderer.render_pdf(req.resume)
    return evaluate_ats(req.resume, req.job_description, ats_text=metrics.ats_text)

