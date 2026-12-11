const API_URL =
    process.env.NEXT_PUBLIC_API_URL ||
    "http://127.0.0.1:8000";

interface HintRequest {
    problem_statement: string;
    code: string;
    question: string;
    execution_context?: ExecutionContext | null;
}

interface HintResponse {
    hint: string;
}

export async function getHint(
    request: HintRequest
): Promise<HintResponse> {

    const response = await fetch(`${API_URL}/hint`, {
        method: "POST",

        headers: {
            "Content-Type": "application/json",
        },

        body: JSON.stringify(request),
    });

    if (!response.ok) {
        throw new Error(
            `Failed to generate hint (${response.status})`
        );
    }

    return await response.json();
}


export interface RunRequest {
    code: string;
    stdin: string;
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

    total_runtime: number;
    max_memory: number;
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
    code: string;
    context: ExecutionContext;
}