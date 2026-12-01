from pydantic import BaseModel, Field


class SummaryRequest(BaseModel):
    text: str


class SummaryResponse(BaseModel):
    summary: str


# Single source of truth: Gemini is constrained to this schema (response_schema)
# and FastAPI validates/documents the same model (response_model).
class FormattedSummaryResponse(BaseModel):
    summary: str = Field(description="One-line summary of the audio")
    name: str | None = Field(default=None, description="Person name mentioned, if any")
    place: str | None = Field(default=None, description="Place mentioned, if any")
