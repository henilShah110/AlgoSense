from typing import Literal

from pydantic import BaseModel, Field


class RetrievedSource(BaseModel):

    chunk_id: str

    source: str

    topic: str

    title: str

    min_hint_level: int = Field(
        ge=1,
        le=5,
    )

    similarity: float = Field(
        ge=-1.0,
        le=1.0,
    )


class RetrievalMetadata(BaseModel):

    status: Literal[
        "retrieved",
        "no_match",
        "unavailable",
    ]

    embedding_model: str

    latency_ms: int = Field(
        ge=0,
    )

    sources: list[RetrievedSource] = Field(
        default_factory=list,
    )