from __future__ import annotations

from pydantic import BaseModel, Field


class Word(BaseModel):
    word: str
    start: float = Field(ge=0.0)
    end: float = Field(ge=0.0)
    probability: float = Field(ge=0.0, le=1.0)

    model_config = {"frozen": True}  # pyright: ignore[reportUnannotatedClassAttribute]


class Segment(BaseModel):
    id: int = Field(ge=0)
    text: str
    start: float = Field(ge=0.0)
    end: float = Field(ge=0.0)
    words: list[Word] | None = None

    model_config = {"frozen": True}  # pyright: ignore[reportUnannotatedClassAttribute]


class Transcription(BaseModel):
    text: str
    segments: list[Segment]
    language: str
    task: str
    duration: float = Field(ge=0.0)
    file: str
    audio_id: str | None = None

    model_config = {"frozen": True}  # pyright: ignore[reportUnannotatedClassAttribute]

    def to_dict(self) -> dict[str, object]:
        return self.model_dump()
