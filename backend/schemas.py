from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

import uuid
from datetime import datetime

from coaching_schemas import CoachingResponse

from rag_schemas import RetrievalMetadata

class ExecutionContext(BaseModel):

    source: Literal["run", "submit"]

    status: str = Field(
        min_length=1,
        max_length=100
    )

    status_id: int | None = None

    # Custom execution information

    stdin: str | None = Field(
        default=None,
        max_length=10000
    )

    stdout: str | None = Field(
        default=None,
        max_length=10000
    )

    stderr: str | None = Field(
        default=None,
        max_length=10000
    )

    compile_output: str | None = Field(
        default=None,
        max_length=10000
    )

    message: str | None = Field(
        default=None,
        max_length=10000
    )

    # Performance information

    time: float | None = Field(
        default=None,
        ge=0
    )

    memory: int | None = Field(
        default=None,
        ge=0
    )

    # Submission information

    total_tests: int | None = Field(
        default=None,
        ge=0
    )

    passed_tests: int | None = Field(
        default=None,
        ge=0
    )

    executed_tests: int | None = Field(
        default=None,
        ge=0
    )

    # Failed test information

    failed_test_id: int | None = None

    failed_test_hidden: bool = False

    failed_test_input: str | None = Field(
        default=None,
        max_length=10000
    )

    expected_output: str | None = Field(
        default=None,
        max_length=10000
    )

    actual_output: str | None = Field(
        default=None,
        max_length=10000
    )

# V0.1 - AI Coaching Schemas

class HintRequest(BaseModel):
    session_id: uuid.UUID | None = None
    problem_id: str | int | None = None
    hint_level: int = Field(
        default=1,
        ge=1,
        le=5,
    )
    problem_statement: str = Field(min_length=1)
    code: str = ""
    question: str = Field(min_length=1)
    execution_context: ExecutionContext | None = None
    structured: bool = False


class HintResponse(BaseModel):
    hint: str
    hint_id: uuid.UUID | None = None
    coaching: CoachingResponse | None = None
    requested_hint_level: int | None = None
    effective_hint_level: int | None = None
    guardrail_fallback: bool | None = None
    retrieval: RetrievalMetadata | None = None


class HintSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    session_id: uuid.UUID
    hint_content: str
    hint_level: int
    model_name: str | None
    latency_ms: int | None
    created_at: datetime
    coaching_metadata: CoachingResponse | None = None
    requested_hint_level: int | None = None
    guardrail_fallback: bool | None = None
    retrieval_metadata: RetrievalMetadata | None = None


class HintDetailResponse(HintSummaryResponse):
    code_snapshot: str


# V0.2 - Code Execution Schemas

class RunRequest(BaseModel):
    code: str = Field(
        min_length=1,
        max_length=50000
    )

    stdin: str = Field(
        default="",
        max_length=10000
    )

    session_id: uuid.UUID | None = None
    problem_id: int | None = Field(default=None, gt=0)

class RunResponse(BaseModel):
    status_id: int
    status: str

    stdout: str | None = None
    stderr: str | None = None

    compile_output: str | None = None
    message: str | None = None

    time: float | None = None
    memory: int | None = None

    submission_id: uuid.UUID | None = None
    session_status: str | None = None


# Problem Registry Schemas

class TestCase(BaseModel):
    id: int
    stdin: str
    expected_output: str
    is_hidden: bool = True #not visible to user


class Problem(BaseModel):
    id: int
    title: str
    difficulty: str
    statement: str
    input_format: str
    output_format: str
    constraints: list[str]
    test_cases: list[TestCase]


# Evaluation Schemas

class TestCaseResult(BaseModel):

    test_case_id: int

    passed: bool

    status_id: int
    status: str

    is_hidden: bool

    stdin: str | None = None
    expected_output: str | None = None
    actual_output: str | None = None

    stderr: str | None = None
    compile_output: str | None = None
    message: str | None = None

    time: float | None = None
    memory: int | None = None


class EvaluationResult(BaseModel):

    problem_id: int

    status_id: int
    verdict: str

    total_tests: int
    passed_tests: int
    executed_tests: int

    results: list[TestCaseResult]

    total_runtime: float | None
    max_memory: int | None

    submission_id: uuid.UUID | None = None
    session_status: str | None = None


# Submission Schemas

class SubmitRequest(BaseModel):

    problem_id: int = Field(gt=0)

    code: str = Field(
        min_length=1,
        max_length=50000
    )

    session_id: uuid.UUID | None = None


class SampleTestCaseResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    input_data: str
    expected_output: str


class ProblemSummaryResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: str
    title: str
    difficulty: Literal[
        "easy",
        "medium",
        "hard",
    ]
    tags: list[str]


class ProblemDetailResponse(
    ProblemSummaryResponse
):

    statement: str
    constraints: str
    input_format: str
    output_format: str

    time_limit_ms: int
    memory_limit_mb: int

    examples: list[SampleTestCaseResponse]


class StartSessionRequest(BaseModel):

    problem_id: str = Field(
        min_length=1,
        max_length=100,
    )

    initial_code: str = Field(
        default="",
        max_length=100_000,
    )

    language: Literal["cpp"] = "cpp"


class SaveSessionCodeRequest(BaseModel):

    code: str = Field(
        max_length=100_000,
    )


class PracticeSessionResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: uuid.UUID
    problem_id: str
    current_code: str
    language: str

    status: Literal[
        "active",
        "completed",
        "abandoned",
    ]

    started_at: datetime
    updated_at: datetime
    completed_at: datetime | None


class StartSessionResponse(BaseModel):

    session: PracticeSessionResponse
    created: bool


class PracticeSessionSummaryResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: uuid.UUID
    problem_id: str
    language: str

    status: Literal[
        "active",
        "completed",
        "abandoned",
    ]

    started_at: datetime
    updated_at: datetime
    completed_at: datetime | None


class SubmissionSummaryResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: uuid.UUID
    session_id: uuid.UUID

    language: str
    execution_type: Literal["run", "submit"]

    verdict: str

    execution_time_ms: float | None
    memory_used_kb: int | None

    passed_test_cases: int
    total_test_cases: int

    created_at: datetime


class SubmissionDetailResponse(
    SubmissionSummaryResponse
):

    source_code: str


