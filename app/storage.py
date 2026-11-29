from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from .models import ResumeData, VariantCreateRequest, VariantDocument, VariantSummary, VariantUpdateRequest
from .seed_data import build_initial_master_resume

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("DATA_DIR", str(BASE_DIR / "data")))
MASTER_PATH = DATA_DIR / "master.json"
VARIANTS_DIR = DATA_DIR / "variants"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return slug or "variant"


def ensure_storage() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    VARIANTS_DIR.mkdir(parents=True, exist_ok=True)
    if not MASTER_PATH.exists():
        master = build_initial_master_resume()
        save_master(master)


def load_master() -> ResumeData:
    ensure_storage()
    raw = json.loads(MASTER_PATH.read_text(encoding="utf-8"))
    return ResumeData.model_validate(raw)


def save_master(resume: ResumeData) -> ResumeData:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    MASTER_PATH.write_text(resume.model_dump_json(indent=2), encoding="utf-8")
    return resume


def reset_master_to_seed() -> ResumeData:
    master = build_initial_master_resume()
    return save_master(master)


def list_variants() -> List[VariantSummary]:
    ensure_storage()
    summaries: List[VariantSummary] = []
    for path in sorted(VARIANTS_DIR.glob("*.json")):
        try:
            doc = VariantDocument.model_validate_json(path.read_text(encoding="utf-8"))
            summaries.append(
                VariantSummary(
                    id=doc.id,
                    name=doc.name,
                    company=doc.company,
                    role=doc.role,
                    updated_at=doc.updated_at,
                )
            )
        except Exception:
            continue
    summaries.sort(key=lambda item: item.updated_at, reverse=True)
    return summaries


def get_variant(variant_id: str) -> Optional[VariantDocument]:
    ensure_storage()
    safe_id = _slugify(variant_id)
    path = VARIANTS_DIR / f"{safe_id}.json"
    if not path.exists():
        return None
    return VariantDocument.model_validate_json(path.read_text(encoding="utf-8"))


def create_variant(req: VariantCreateRequest) -> VariantDocument:
    ensure_storage()
    base_id = _slugify(f"{req.company}-{req.name}" if req.company else req.name)
    candidate = base_id
    counter = 2
    while (VARIANTS_DIR / f"{candidate}.json").exists():
        candidate = f"{base_id}-{counter}"
        counter += 1

    resume_data = req.resume if req.resume is not None else load_master()
    doc = VariantDocument(
        id=candidate,
        name=req.name.strip() or candidate,
        company=req.company.strip(),
        role=req.role.strip(),
        job_description=req.job_description,
        updated_at=_now_iso(),
        resume=resume_data,
    )
    (VARIANTS_DIR / f"{candidate}.json").write_text(doc.model_dump_json(indent=2), encoding="utf-8")
    return doc


def update_variant(variant_id: str, req: VariantUpdateRequest) -> Optional[VariantDocument]:
    existing = get_variant(variant_id)
    if existing is None:
        return None
    updated = VariantDocument(
        id=existing.id,
        name=req.name.strip() if req.name is not None else existing.name,
        company=req.company.strip() if req.company is not None else existing.company,
        role=req.role.strip() if req.role is not None else existing.role,
        job_description=req.job_description if req.job_description is not None else existing.job_description,
        updated_at=_now_iso(),
        resume=req.resume if req.resume is not None else existing.resume,
    )
    (VARIANTS_DIR / f"{existing.id}.json").write_text(updated.model_dump_json(indent=2), encoding="utf-8")
    return updated


def delete_variant(variant_id: str) -> bool:
    ensure_storage()
    safe_id = _slugify(variant_id)
    path = VARIANTS_DIR / f"{safe_id}.json"
    if not path.exists():
        return False
    path.unlink()
    return True

