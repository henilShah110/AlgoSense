import type {
    ExecutionContext,
    RunResponse,
    EvaluationResult,
} from "@/lib/api";


const MAX_CONTEXT_FIELD_LENGTH = 10000;


function limitText(
    value: string | null | undefined
): string | null {

    if (value == null) {
        return null;
    }

    return value.slice(
        0,
        MAX_CONTEXT_FIELD_LENGTH
    );
}


export function createRunContext(
    result: RunResponse,
    stdin: string
): ExecutionContext {

    return {
        source: "run",

        status: result.status,
        status_id: result.status_id,

        stdin: limitText(stdin),
        stdout: limitText(result.stdout),
        stderr: limitText(result.stderr),

        compile_output: limitText(
            result.compile_output
        ),

        message: limitText(result.message),

        time: result.time,
        memory: result.memory,
    };
}


export function createSubmissionContext(
    result: EvaluationResult
): ExecutionContext {

    const failedTest = result.results.find(
        (test) => !test.passed
    );

    const isHidden = failedTest?.is_hidden ?? false;

    return {
        source: "submit",

        status: result.verdict,
        status_id: result.status_id,

        total_tests: result.total_tests,
        passed_tests: result.passed_tests,
        executed_tests: result.executed_tests,

        time: result.total_runtime,
        memory: result.max_memory,

        failed_test_id:
            failedTest?.test_case_id ?? null,

        failed_test_hidden: isHidden,

        failed_test_input: isHidden
            ? null
            : limitText(failedTest?.stdin),

        expected_output: isHidden
            ? null
            : limitText(failedTest?.expected_output),

        actual_output: isHidden
            ? null
            : limitText(failedTest?.actual_output),

        stderr: isHidden
            ? null
            : limitText(failedTest?.stderr),

        compile_output: isHidden
            ? null
            : limitText(failedTest?.compile_output),

        message: isHidden
            ? null
            : limitText(failedTest?.message),
    };
}