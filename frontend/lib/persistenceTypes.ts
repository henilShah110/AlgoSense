// Database-backed problem API types

export type Difficulty =
    | "easy"
    | "medium"
    | "hard";


export interface SampleTestCaseResponse {
    input_data: string;
    expected_output: string;
}


export interface ProblemSummaryResponse {
    id: string;
    title: string;
    difficulty: Difficulty;
    tags: string[];
}


export interface ProblemDetailResponse
    extends ProblemSummaryResponse {

    statement: string;
    constraints: string;

    input_format: string;
    output_format: string;

    time_limit_ms: number;
    memory_limit_mb: number;

    examples: SampleTestCaseResponse[];
}

// Practice session types

export type SessionStatus =
    | "active"
    | "completed"
    | "abandoned";


export interface StartSessionRequest {
    problem_id: string;
    initial_code?: string;
    language?: "cpp";
}


export interface PracticeSessionSummary {
    id: string;
    problem_id: string;

    language: string;
    status: SessionStatus;

    started_at: string;
    updated_at: string;
    completed_at: string | null;
}


export interface PracticeSession
    extends PracticeSessionSummary {

    current_code: string;
}


export interface StartSessionResponse {
    session: PracticeSession;
    created: boolean;
}


export interface SaveSessionCodeRequest {
    code: string;
}

// Submission history types

export type ExecutionType =
    | "run"
    | "submit";


export interface SubmissionSummary {
    id: string;
    session_id: string;

    language: string;
    execution_type: ExecutionType;

    verdict: string;

    execution_time_ms: number | null;
    memory_used_kb: number | null;

    passed_test_cases: number;
    total_test_cases: number;

    created_at: string;
}


export interface SubmissionDetail
    extends SubmissionSummary {

    source_code: string;
}

// AI hint history types

export type HintLevel = 1 | 2 | 3 | 4 | 5;

export type MistakeType =
    | "none"
    | "conceptual"
    | "algorithmic"
    | "logical"
    | "implementation"
    | "syntax"
    | "runtime"
    | "complexity"
    | "edge_case"
    | "unknown";

export interface CoachingResponse {
    mistake_type: MistakeType;
    diagnosis: string;
    hint: string;
    guiding_question: string;
    confidence: number;
    estimated_time_complexity?: string | null;
    estimated_space_complexity?: string | null;
}


export interface HintSummary {
    id: string;
    session_id: string;

    hint_content: string;
    hint_level: number;
    coaching_metadata?: CoachingResponse | null;
    requested_hint_level?: HintLevel | null;
    guardrail_fallback?: boolean | null;

    model_name: string | null;
    latency_ms: number | null;

    created_at: string;
    
    retrieval_metadata?: RetrievalMetadata | null;
}


export interface HintDetail
    extends HintSummary {

    code_snapshot: string;
}

export interface RetrievedSource {
    chunk_id: string;
    source: string;
    topic: string;
    title: string;
    min_hint_level: number;
    similarity: number;
}

export interface RetrievalMetadata {
    status: "retrieved" | "no_match" | "unavailable";
    embedding_model: string;
    latency_ms: number;
    sources: RetrievedSource[];
}