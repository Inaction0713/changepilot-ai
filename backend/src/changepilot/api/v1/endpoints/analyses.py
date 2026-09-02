from fastapi import APIRouter

from changepilot.schemas.analysis import AnalysisPreviewRequest
from changepilot.schemas.diff import DiffResult
from changepilot.services.diff_service import compare_prds

router = APIRouter(prefix="/analyses", tags=["analyses"])


@router.post("/preview", response_model=DiffResult)
async def preview_analysis(
    request: AnalysisPreviewRequest,
) -> DiffResult:
    return compare_prds(
        before_document=request.before_document,
        after_document=request.after_document,
    )
