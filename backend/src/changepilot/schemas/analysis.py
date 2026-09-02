from pydantic import BaseModel, Field


class AnalysisPreviewRequest(BaseModel):
    before_document: str = Field(min_length=1)
    after_document: str = Field(min_length=1)
