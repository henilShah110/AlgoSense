import type {
    Difficulty,
    ProblemSummaryResponse,
    ProblemDetailResponse,
    SessionStatus,
    StartSessionRequest,
    StartSessionResponse,
    PracticeSession,
    PracticeSessionSummary,
    SaveSessionCodeRequest,
    ExecutionType,
    SubmissionSummary,
    SubmissionDetail,
    HintLevel,
    CoachingResponse,
    HintSummary,
    HintDetail,
} from "./persistenceTypes";

import type {
    RetrievalMetadata,
} from "@/lib/persistenceTypes";

const API_URL =
    process.env.NEXT_PUBLIC_API_URL ||
    "http://127.0.0.1:8000";

export class ApiError extends Error {
    status: number;

    constructor(
        message: string,
        status: number
    ) {
        super(message);

        this.name = "ApiError";
        this.status = status;
    }
}

async function apiRequest<T>(
    endpoint: string,
    options: RequestInit = {}
): Promise<T> {

    const headers = new Headers(options.headers);

    if (
        options.body !== undefined &&
        !headers.has("Content-Type")
    ) {
        headers.set(
            "Content-Type",
            "application/json"
        );
    }

    const response = await fetch(
        `${API_URL}${endpoint}`,
        {
            ...options,
            headers,
            cache: "no-store",
        }
    );

    if (!response.ok) {

        const error = await response
            .json()
            .catch(() => null);

        const message =
            typeof error?.detail === "string"
                ? error.detail
                : `Request failed (${response.status})`;

        throw new ApiError(
            message,
            response.status
        );
    }

    return await response.json() as T;
}


export interface HintRequest {
    problem_statement: string;
    code: string;
    question: string;
    execution_context?: ExecutionContext | null;
    session_id?: string | null;
    problem_id?: string | number | null;
    hint_level?: HintLevel;
    structured?: boolean;
}

export interface HintResponse {
    hint: string;
    hint_id?: string | null;
    coaching?: CoachingResponse | null;
    requested_hint_level?: HintLevel | null;
    effective_hint_level?: HintLevel | null;
    guardrail_fallback?: boolean | null;
    retrieval?: RetrievalMetadata | null;
}

export async function getHint(
    request: HintRequest,
    signal?: AbortSignal,
): Promise<HintResponse> {
    return apiRequest<HintResponse>("/hint", {
        method: "POST",
        body: JSON.stringify(request),
        signal,
    });
}


export interface RunRequest {
    code: string;
    stdin: string;

    session_id?: string | null;
    problem_id?: number | null;
}

export interface RunResponse {
    status_id: number;
    status: string;

    stdout: string | null;
    stderr: string | null;

    compile_output: string | null;
    message: string | null;

    time: number | null;
    memory: number | null;

    submission_id?: string | null;
    session_status?: SessionStatus | null;
}

export async function runCode(
    request: RunRequest
): Promise<RunResponse> {

    const response = await fetch(`${API_URL}/run`, {
        method: "POST",

        headers: {
            "Content-Type": "application/json",
        },

        body: JSON.stringify(request),
    });

    if (!response.ok) {
        const error = await response.json().catch(() => null);

        throw new Error(
            typeof error?.detail === "string"
                ? error.detail
                : `Execution failed (${response.status})`
        );
    }

    return await response.json();
}


// Submission API

export interface SubmitRequest {
    problem_id: number;
    code: string;

    session_id?: string | null;
}


export interface TestCaseResult {
    test_case_id: number;

    passed: boolean;

    status_id: number;
    status: string;

    is_hidden: boolean;

    stdin: string | null;
    expected_output: string | null;
    actual_output: string | null;

    stderr: string | null;
    compile_output: string | null;
    message: string | null;

    time: number | null;
    memory: number | null;
}


export interface EvaluationResult {
    problem_id: number;

    status_id: number;
    verdict: string;

    total_tests: number;
    passed_tests: number;
    executed_tests: number;

    results: TestCaseResult[];

    total_runtime: number | null;
    max_memory: number | null;

    submission_id?: string | null;
    session_status?: SessionStatus | null;
}


export async function submitCode(
    request: SubmitRequest
): Promise<EvaluationResult> {

    const response = await fetch(`${API_URL}/submit`, {
        method: "POST",

        headers: {
            "Content-Type": "application/json",
        },

        body: JSON.stringify(request),
    });

    if (!response.ok) {

        const error = await response.json().catch(() => null);

        throw new Error(
            typeof error?.detail === "string"
                ? error.detail
                : `Submission failed (${response.status})`
        );
    }

    return await response.json();
}


//Contains execution evidence for the AI
export interface ExecutionContext {
    source: "run" | "submit";

    status: string;
    status_id?: number | null;

    // Custom execution
    stdin?: string | null;
    stdout?: string | null;
    stderr?: string | null;
    compile_output?: string | null;
    message?: string | null;

    // Performance
    time?: number | null;
    memory?: number | null;

    // Submission statistics
    total_tests?: number | null;
    passed_tests?: number | null;
    executed_tests?: number | null;

    // Failed test information
    failed_test_id?: number | null;
    failed_test_hidden?: boolean;

    failed_test_input?: string | null;
    expected_output?: string | null;
    actual_output?: string | null;
}


//Associates that evidence with a specific problem and source code
export interface ExecutionSnapshot {
    problemId: number;

    sessionId: string;
    submissionId: string | null;

    code: string;

    context: ExecutionContext;
}

// Problem API

export interface ProblemFilters {
    difficulty?: Difficulty;
    tag?: string;
    limit?: number;
    offset?: number;
}


export async function getProblems(
    filters: ProblemFilters = {}
): Promise<ProblemSummaryResponse[]> {

    const params = new URLSearchParams();

    if (filters.difficulty !== undefined) {
        params.set(
            "difficulty",
            filters.difficulty
        );
    }

    if (filters.tag !== undefined) {
        params.set("tag", filters.tag);
    }

    if (filters.limit !== undefined) {
        params.set(
            "limit",
            String(filters.limit)
        );
    }

    if (filters.offset !== undefined) {
        params.set(
            "offset",
            String(filters.offset)
        );
    }

    const query = params.toString();

    return apiRequest<ProblemSummaryResponse[]>(
        `/problems${query ? `?${query}` : ""}`
    );
}


export async function getProblem(
    problemId: string | number,
    signal?: AbortSignal
): Promise<ProblemDetailResponse> {

    return apiRequest<ProblemDetailResponse>(
        `/problems/${encodeURIComponent(String(problemId))}`,
        { signal }
    );
}

// Practice session API

export async function startSession(
    request: StartSessionRequest,
    signal?: AbortSignal
): Promise<StartSessionResponse> {

    return apiRequest<StartSessionResponse>(
        "/sessions",
        {
            method: "POST",
            body: JSON.stringify(request),
            signal,
        }
    );
}


export async function getSession(
    sessionId: string
): Promise<PracticeSession> {

    return apiRequest<PracticeSession>(
        `/sessions/${encodeURIComponent(sessionId)}`
    );
}


export async function saveSessionCode(
    sessionId: string,
    request: SaveSessionCodeRequest
): Promise<PracticeSession> {

    return apiRequest<PracticeSession>(
        `/sessions/${encodeURIComponent(sessionId)}/code`,
        {
            method: "PATCH",
            body: JSON.stringify(request),
        }
    );
}


export async function abandonSession(
    sessionId: string
): Promise<PracticeSession> {

    return apiRequest<PracticeSession>(
        `/sessions/${encodeURIComponent(sessionId)}/abandon`,
        {
            method: "POST",
        }
    );
}


export async function getSessionHistory(
    problemId?: string,
    status?: SessionStatus,
    limit: number = 50,
    offset: number = 0
): Promise<PracticeSessionSummary[]> {

    const params = new URLSearchParams({
        limit: String(limit),
        offset: String(offset),
    });

    if (problemId !== undefined) {
        params.set("problem_id", problemId);
    }

    if (status !== undefined) {
        params.set("status", status);
    }

    return apiRequest<PracticeSessionSummary[]>(
        `/sessions?${params.toString()}`
    );
}

// Submission history API

export interface SubmissionFilters {
    session_id?: string;
    execution_type?: ExecutionType;
    verdict?: string;

    limit?: number;
    offset?: number;
}


export async function getSubmissions(
    filters: SubmissionFilters = {}
): Promise<SubmissionSummary[]> {

    const params = new URLSearchParams();

    if (filters.session_id !== undefined) {
        params.set(
            "session_id",
            filters.session_id
        );
    }

    if (filters.execution_type !== undefined) {
        params.set(
            "execution_type",
            filters.execution_type
        );
    }

    if (filters.verdict !== undefined) {
        params.set("verdict", filters.verdict);
    }

    if (filters.limit !== undefined) {
        params.set(
            "limit",
            String(filters.limit)
        );
    }

    if (filters.offset !== undefined) {
        params.set(
            "offset",
            String(filters.offset)
        );
    }

    const query = params.toString();

    return apiRequest<SubmissionSummary[]>(
        `/submissions${query ? `?${query}` : ""}`
    );
}


export async function getSubmission(
    submissionId: string
): Promise<SubmissionDetail> {

    return apiRequest<SubmissionDetail>(
        `/submissions/${encodeURIComponent(submissionId)}`
    );
}

// Hint history API

export async function getHintHistory(
    sessionId?: string,
    limit: number = 50,
    offset: number = 0,
    signal?: AbortSignal,
): Promise<HintSummary[]> {

    const params = new URLSearchParams({
        limit: String(limit),
        offset: String(offset),
    });

    if (sessionId !== undefined) {
        params.set("session_id", sessionId);
    }

    return apiRequest<HintSummary[]>(
        `/hints?${params.toString()}`,
        { signal }
    );
}


export async function getHintDetail(
    hintId: string,
    signal?: AbortSignal,
): Promise<HintDetail> {

    return apiRequest<HintDetail>(
        `/hints/${encodeURIComponent(hintId)}`,
        { signal }
    );
}