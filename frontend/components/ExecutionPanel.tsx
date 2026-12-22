"use client";

import { useState } from "react";

import {
    runCode,
    submitCode,
    type RunResponse,
    type EvaluationResult,
    type ExecutionSnapshot,
} from "@/lib/api";

import SubmissionResult from "@/components/SubmissionResult";

import {
    createRunContext,
    createSubmissionContext,
} from "@/lib/executionContext";

interface ExecutionPanelProps {
    code: string;
    problemId: number;

    sessionId: string;
    sessionActive: boolean;

    canSubmit: boolean;

    onSubmittingChange: (
        submitting: boolean
    ) => void;

    onSessionCompleted: (
        sessionId: string
    ) => void;

    onExecutionComplete: (
        snapshot: ExecutionSnapshot
    ) => void;
}


export default function ExecutionPanel({
    code,
    problemId,

    sessionId,
    sessionActive,

    canSubmit,

    onSubmittingChange,
    onSessionCompleted,
    onExecutionComplete,

}: ExecutionPanelProps) {

    const [stdin, setStdin] = useState("");

    const [result, setResult] =
        useState<RunResponse | null>(null);

    const [submissionResult, setSubmissionResult] =
        useState<EvaluationResult | null>(null);

    const [loading, setLoading] = useState(false);

    const [submitting, setSubmitting] = useState(false);

    const [error, setError] = useState("");

    const busy = loading || submitting;


    async function handleRun() {

        if (
            !code.trim() ||
            busy ||
            !sessionActive
        ) {
            return;
        }

        setLoading(true);
        setError("");
        setResult(null);

        try {

            const executedCode = code;

            const executedInput = stdin;

            const executedProblemId = problemId;

            const executedSessionId = sessionId;

            const response = await runCode({
                code: executedCode,
                stdin: executedInput,

                problem_id: executedProblemId,
                session_id: executedSessionId,
            });

            setResult(response);

            onExecutionComplete({
                problemId: executedProblemId,

                sessionId: executedSessionId,

                submissionId:
                    response.submission_id ?? null,

                code: executedCode,

                context: createRunContext(
                    response,
                    executedInput
                ),
            });

        } catch (err) {

            setError(
                err instanceof Error
                    ? err.message
                    : "Failed to execute code."
            );

        } finally {

            setLoading(false);
        }
    }

    async function handleSubmit() {

        if (
            !code.trim() ||
            busy ||
            !sessionActive ||
            !canSubmit
        ) {
            return;
        }

        setSubmitting(true);

        onSubmittingChange(true);

        setError("");

        setSubmissionResult(null);

        try {

            const executedCode = code;

            const executedProblemId = problemId;

            const executedSessionId = sessionId;

            const response = await submitCode({
                problem_id: executedProblemId,
                code: executedCode,
                session_id: executedSessionId,
            });

            setSubmissionResult(response);

            onExecutionComplete({
                problemId: executedProblemId,

                sessionId: executedSessionId,

                submissionId:
                    response.submission_id ?? null,

                code: executedCode,

                context:
                    createSubmissionContext(response),
            });

            if (
                response.session_status === "completed"
            ) {

                onSessionCompleted(
                    executedSessionId
                );
            }

        } catch (err) {

            setError(
                err instanceof Error
                    ? err.message
                    : "Failed to submit code."
            );

        } finally {

            setSubmitting(false);

            onSubmittingChange(false);
        }
    }


    return (

        <section className="rounded-xl border border-zinc-800 bg-zinc-900 p-5">

            {/* Header */}

            <div className="mb-4 flex flex-wrap items-center
                            justify-between gap-3">

                <h2 className="text-lg font-semibold text-white">
                    Code Execution
                </h2>

                <div className="flex gap-2">

                    <button
                        onClick={handleRun}
                        disabled={
                            busy ||
                            !code.trim() ||
                            !sessionActive
                        }
                        className="rounded-lg bg-zinc-700 px-5 py-2
                                font-medium text-white transition
                                hover:bg-zinc-600
                                disabled:cursor-not-allowed
                                disabled:opacity-50"
                    >
                        {loading ? "Running..." : "Run Code"}
                    </button>


                    <button
                        onClick={handleSubmit}
                        disabled={
                            busy ||
                            !code.trim() ||
                            !sessionActive ||
                            !canSubmit
                        }
                        title={
                            !sessionActive
                                ? "This practice session is no longer active."
                                : !canSubmit
                                ? "Wait for your code to finish saving."
                                : "Submit your solution"
                        }
                        className="rounded-lg bg-green-600 px-5 py-2
                                font-medium text-white transition
                                hover:bg-green-500
                                disabled:cursor-not-allowed
                                disabled:opacity-50"
                    >
                        {submitting ? "Judging..." : "Submit"}
                    </button>

                </div>

            </div>


            {/* Input and Output */}

            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">

                <div>

                    <label
                        htmlFor="custom-input"
                        className="mb-2 block text-sm text-zinc-400"
                    >
                        Custom Input
                    </label>

                    <textarea
                        id="custom-input"
                        value={stdin}
                        onChange={(e) => setStdin(e.target.value)}
                        disabled={busy || !sessionActive}
                        maxLength={10000}
                        placeholder="Enter input here..."
                        className="h-36 w-full resize-y rounded-lg
                                   border border-zinc-700 bg-zinc-950
                                   p-3 font-mono text-sm text-white
                                   outline-none focus:border-blue-500"
                    />

                </div>


                <div>

                    <h3 className="mb-2 text-sm text-zinc-400">
                        Standard Output
                    </h3>

                    <pre className="h-36 overflow-auto rounded-lg
                                    border border-zinc-700 bg-zinc-950
                                    p-3 font-mono text-sm text-zinc-200
                                    whitespace-pre-wrap break-words">

                        {loading
                            ? "Compiling and executing..."
                            : result
                                ? result.stdout || "(No output)"
                                : "Output will appear here."}

                    </pre>

                </div>

            </div>


            {/* API Errors */}

            {error && (

                <div className="mt-4 rounded-lg border border-red-900
                                bg-red-950/40 p-3 text-sm text-red-400">

                    {error}

                </div>
            )}


            {/* Execution Result */}

            {result && (

                <div className="mt-4 space-y-4">

                    <div className="flex flex-wrap items-center
                                    justify-between gap-3
                                    rounded-lg bg-zinc-950 p-3">

                        <span
                            className={`font-semibold ${
                                result.status_id === 3
                                    ? "text-green-400"
                                    : "text-red-400"
                            }`}
                        >
                            {result.status}
                        </span>

                        <div className="flex gap-4 text-sm text-zinc-400">

                            <span>
                                Runtime:{" "}
                                {result.time !== null
                                    ? `${(result.time * 1000).toFixed(2)} ms`
                                    : "N/A"}
                            </span>

                            <span>
                                Memory:{" "}
                                {result.memory !== null
                                    ? `${result.memory} KB`
                                    : "N/A"}
                            </span>

                        </div>

                    </div>


                    {/* Compiler Diagnostics */}

                    {result.compile_output && (

                        <div>

                            <h3 className="mb-2 text-sm font-medium
                                           text-red-400">
                                Compilation Output
                            </h3>

                            <pre className="overflow-auto rounded-lg
                                            border border-red-900
                                            bg-zinc-950 p-3 font-mono
                                            text-sm text-red-300
                                            whitespace-pre-wrap break-words">
                                {result.compile_output}
                            </pre>

                        </div>
                    )}


                    {/* Standard Error */}

                    {result.stderr && (

                        <div>

                            <h3 className="mb-2 text-sm font-medium
                                           text-yellow-400">
                                Standard Error
                            </h3>

                            <pre className="overflow-auto rounded-lg
                                            border border-zinc-700
                                            bg-zinc-950 p-3 font-mono
                                            text-sm text-yellow-300
                                            whitespace-pre-wrap break-words">
                                {result.stderr}
                            </pre>

                        </div>
                    )}


                    {/* Execution Message */}

                    {result.message && (

                        <div className="rounded-lg border border-zinc-700
                                        bg-zinc-950 p-3 text-sm
                                        text-zinc-300">

                            {result.message}

                        </div>
                    )}

                </div>
            )}

            {result?.submission_id && (

                <p className="mt-2 break-all font-mono text-xs text-zinc-500">
                    Run ID:{" "}
                    {result.submission_id}
                </p>

            )}

            {/* Submission Loading State */}

            {submitting && (

                <div className="mt-5 rounded-lg border border-blue-900
                                bg-blue-950/30 p-4">

                    <p className="animate-pulse font-medium text-blue-400">
                        Evaluating submission...
                    </p>

                    <p className="mt-2 text-sm text-zinc-400">
                        Your code is being compiled and tested against
                        the problem&apos;s test cases.
                        This may take several seconds.
                    </p>

                </div>
            )}


            {/* Submission Result */}

            {submissionResult && (

                <div className="mt-5">

                    <SubmissionResult
                        result={submissionResult}
                    />

                    {submissionResult.submission_id && (

                        <p className="mt-2 break-all font-mono text-xs text-zinc-500">
                            Submission ID:{" "}
                            {submissionResult.submission_id}
                        </p>

                    )}

                </div>
            )}

        </section>
    );
}