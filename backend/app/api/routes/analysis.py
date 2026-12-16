import uuid

from fastapi import APIRouter, HTTPException, UploadFile
from sqlalchemy import select

from app.api.deps import DB, CurrentUser, OptionalUser
from app.core.config import get_settings
from app.models import Analysis
from app.schemas.account import AnalysisSummary
from app.schemas.analysis import AnalysisResponse
from app.services.analysis import AnalysisBackendUnavailable, run_analysis
from app.services.analysis import regions as rg
from app.services.analysis.mock import DISCLAIMER

router = APIRouter(prefix="/analyses", tags=["analysis"])

_STATUS = {
    "proceed": "completed",
    "limited": "limited",
    "refer_dermatologist": "referred",
    "retake": "failed",
}


@router.post("", response_model=AnalysisResponse)
async def create_analysis(image: UploadFile, db: DB, user: OptionalUser) -> AnalysisResponse:
    """Anonymous calls are not stored. With a bearer token the result (never the image) is saved."""
    s = get_settings()
    data = await image.read()
    if len(data) > s.max_upload_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail="image_too_large")
    try:
        res = run_analysis(data, s.analysis_backend)
    except AnalysisBackendUnavailable:
        raise HTTPException(status_code=503, detail="model_backend_not_available") from None
    if user is not None:
        rid = uuid.uuid4()
        res.id = str(rid)
        row = Analysis(
            id=rid,
            user_id=user.id,
            status=_STATUS[res.triage.action],
            is_mock=res.is_mock,
            acne=res.acne.model_dump() if res.acne else None,
            wrinkles=res.wrinkles.model_dump() if res.wrinkles else None,
            under_eye=res.under_eye.model_dump() if res.under_eye else None,
            # finding scores and the full response (for reopening from history) ride along here
            triage={
                **res.triage.model_dump(),
                "scores": {k: v.score for k, v in res.scores.items()},
                "full": res.model_dump(mode="json"),
            },
            model_versions=res.model_versions,
        )
        db.add(row)
        db.commit()
    return res


@router.get("", response_model=list[AnalysisSummary])
def history(user: CurrentUser, db: DB) -> list[AnalysisSummary]:
    rows = db.scalars(
        select(Analysis).where(Analysis.user_id == user.id).order_by(Analysis.created_at.desc()).limit(100)
    )
    return [
        AnalysisSummary(
            id=str(a.id),
            created_at=a.created_at,
            status=a.status,
            is_mock=a.is_mock,
            triage_action=(a.triage or {}).get("action"),
            model_versions=a.model_versions or {},
        )
        for a in rows
    ]


@router.get("/{analysis_id}", response_model=AnalysisResponse)
def get_analysis(analysis_id: str, user: CurrentUser, db: DB) -> AnalysisResponse:
    """Reopen a stored analysis (only the owner). Older rows without the full JSON are rebuilt."""
    try:
        aid = uuid.UUID(analysis_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="analysis_not_found") from None
    a = db.get(Analysis, aid)
    if a is None or a.user_id != user.id:
        raise HTTPException(status_code=404, detail="analysis_not_found")
    t = dict(a.triage or {})
    if "full" in t:
        return AnalysisResponse.model_validate({**t["full"], "id": str(a.id)})
    scores = t.pop("scores", {}) or {}
    action = t.get("action", "proceed")
    return AnalysisResponse.model_validate(
        {
            "id": str(a.id),
            "is_mock": a.is_mock,
            "quality": {"status": "retake" if action == "retake" else "accepted", "reasons": []},
            "triage": {"action": action, "reasons": t.get("reasons", [])},
            "acne": a.acne,
            "wrinkles": a.wrinkles,
            "under_eye": a.under_eye,
            "scores": {k: {"score": int(v), "level": rg.level(int(v))} for k, v in scores.items()},
            "model_versions": a.model_versions or {},
            "disclaimer": DISCLAIMER,
        }
    )
