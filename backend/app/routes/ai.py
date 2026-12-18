from fastapi import APIRouter
from pydantic import BaseModel, Field, field_validator
from backend.app.ai_service import suggest_category
from backend.app.schemas import Category

router = APIRouter(prefix="/api/ai", tags=["ai"])


class CategorySuggestRequest(BaseModel):
    description: str = Field(min_length=1, max_length=200)

    @field_validator("description")
    @classmethod
    def check_description(cls, v: str) -> str:
        trimmed = v.strip()
        if not (1 <= len(trimmed) <= 200):
            raise ValueError("Description must be 1-200 characters")
        return trimmed


class CategorySuggestResponse(BaseModel):
    category: Category
    source: str


@router.post("/suggest-category", response_model=CategorySuggestResponse)
def suggest_expense_category(payload: CategorySuggestRequest) -> CategorySuggestResponse:
    result = suggest_category(payload.description)
    return CategorySuggestResponse(
        category=result["category"],
        source=result["source"],
    )
