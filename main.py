from itertools import count
from pathlib import Path

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator

app = FastAPI(
    title="Quests API",
    description="Small FastAPI backend for creating and fetching quests with heart validation (1-3).",
    version="1.0.0",
)

STATIC_DIR = Path(__file__).resolve().parent / "static"


class QuestCreate(BaseModel):
    """Payload for creating a new quest."""

    title: str = Field(..., min_length=1, max_length=200, description="Title of the quest")
    description: str | None = Field(
        default=None,
        max_length=1000,
        description="Optional quest details",
    )
    hearts: int = Field(..., ge=1, le=3, description="Difficulty rating in hearts (1 to 3)")

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str) -> str:
        """Ensure title contains non-whitespace characters."""
        stripped = value.strip()
        if not stripped:
            raise ValueError("title must not be empty or whitespace")
        return stripped

    @field_validator("hearts", mode="before")
    @classmethod
    def reject_boolean_hearts(cls, value: object) -> object:
        """Reject boolean values so True/False are not silently coerced to 1/0."""
        if isinstance(value, bool):
            raise ValueError("hearts must be an integer between 1 and 3, not a boolean")
        return value


class Quest(BaseModel):
    """Stored quest representation."""

    id: str
    title: str
    description: str | None = None
    hearts: int


class QuestCreateResponse(Quest):
    """Success response returned when a quest is created."""

    message: str = "Quest created successfully"


quests_db: dict[str, Quest] = {}
_id_counter = count(1)


def reset_db() -> None:
    """Reset the in-memory store and ID counter (useful for tests)."""
    global _id_counter
    quests_db.clear()
    _id_counter = count(1)


@app.get("/", include_in_schema=False)
def serve_frontend() -> FileResponse:
    """Serve the interactive frontend test page."""
    return FileResponse(STATIC_DIR / "index.html")


@app.post(
    "/quests",
    response_model=QuestCreateResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_quest(payload: QuestCreate) -> QuestCreateResponse:
    """Create a quest with validated hearts (1-3) and return a success response."""
    quest_id = str(next(_id_counter))
    quest = Quest(
        id=quest_id,
        title=payload.title.strip(),
        description=payload.description.strip() if payload.description else None,
        hearts=payload.hearts,
    )
    quests_db[quest_id] = quest
    return QuestCreateResponse(**quest.model_dump(), message="Quest created successfully")


@app.get("/quests", response_model=list[Quest])
def list_quests() -> list[Quest]:
    """List all created quests."""
    return list(quests_db.values())


@app.get("/quests/{quest_id}", response_model=Quest)
def get_quest(quest_id: str) -> Quest:
    """Fetch a single quest by ID or return 404 if unknown."""
    quest = quests_db.get(quest_id)
    if quest is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Quest '{quest_id}' not found",
        )
    return quest
