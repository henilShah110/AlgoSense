from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


MistakeType = Literal[
    "none",
    "conceptual",
    "algorithmic",
    "logical",
    "implementation",
    "syntax",
    "runtime",
    "complexity",
    "edge_case",
    "unknown",
]


class CoachingResponse(BaseModel):

    model_config = ConfigDict(extra="forbid")

    mistake_type: MistakeType

    diagnosis: str = Field(
        min_length=1,
        max_length=1000,
    )

    hint: str = Field(
        min_length=1,
        max_length=1500,
    )

    guiding_question: str = Field(
        min_length=1,
        max_length=500,
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0,
    )

    estimated_time_complexity: str | None = None

    estimated_space_complexity: str | None = None