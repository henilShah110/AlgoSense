"use client";

import { useState } from "react";
import {
    getHint,
    type ExecutionContext,
} from "@/lib/api";

import type {
    HintLevel,
} from "@/lib/persistenceTypes";
import type { Problem } from "@/lib/problems";

interface AICoachProps {
    problem: Problem;
    code: string;

    sessionId: string;
    sessionActive: boolean;
    onHintSaved: (hintId: string) => void;

    executionContext: ExecutionContext | null;
    hasStaleExecutionContext: boolean;
}
interface HintSnapshot {
    problemId: number;
    sessionId: string;

    hintId: string | null;
    hintLevel: HintLevel;

    code: string;
    question: string;
    hint: string;
}

export default function AICoach({
    problem,
    code,
    sessionId,
    sessionActive,
    onHintSaved,
    executionContext,
    hasStaleExecutionContext
}: AICoachProps) {

    const [question, setQuestion] = useState("");

    const [hintLevel, setHintLevel] =
        useState<HintLevel>(1); //Every new practice attempt starts at Level 1 assistance

    const [hintSnapshot, setHintSnapshot] =
    useState<HintSnapshot | null>(null);

    const hint = hintSnapshot?.hint ?? "";

    const isHintStale =
        hintSnapshot !== null &&
        (
            hintSnapshot.problemId !== problem.id ||
            hintSnapshot.sessionId !== sessionId ||
            hintSnapshot.code !== code
        );

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    async function handleSubmit() {

        if (
            !question.trim() ||
            loading ||
            !sessionActive
        ) {
            return;
        }

        setLoading(true);
        setError("");

        try {

            const problemContext = [
                problem.title,
                problem.statement,
                "Examples:",
                ...problem.examples,
                "Constraints:",
                ...problem.constraints,
            ].join("\n");

            const requestedCode = code;
            const requestedProblemId = problem.id;
            const requestedSessionId = sessionId;
            const requestedQuestion = question.trim();
            const requestedContext = executionContext;
            const requestedLevel = hintLevel;

            const response = await getHint({

                problem_statement: problemContext,

                problem_id: requestedProblemId,

                session_id: requestedSessionId,

                code: requestedCode,

                question: requestedQuestion,

                hint_level: requestedLevel,

                execution_context: requestedContext,
            });

            if (response.hint_id) {
                onHintSaved(response.hint_id);
            }

            setHintSnapshot({
                problemId: requestedProblemId,
                sessionId: requestedSessionId,

                hintId: response.hint_id ?? null,
                hintLevel: requestedLevel,

                code: requestedCode,
                question: requestedQuestion,
                hint: response.hint,
            });

            setQuestion("");

        } catch (err) {

            setError(
                err instanceof Error
                    ? err.message
                    : "Failed to generate hint."
            );

        } finally {

            setLoading(false);
        }
    }

    return (
        <div className="rounded-lg border border-zinc-800 bg-zinc-900 p-4">

            <h2 className="text-lg font-bold text-blue-400">
                AlgoSense AI Coach
            </h2>

            <div className="mb-4 mt-4">

                <p className="mb-2 text-xs font-medium uppercase tracking-wider text-zinc-400">
                    Hint level
                </p>

                <div className="grid grid-cols-3 gap-2">

                    {([
                        { level: 1, label: "Nudge" },
                        { level: 2, label: "Direction" },
                        { level: 3, label: "Approach" },
                    ] as const).map(({ level, label }) => (

                        <button
                            key={level}
                            type="button"

                            disabled={
                                loading || !sessionActive
                            }

                            aria-pressed={hintLevel === level}

                            onClick={() => setHintLevel(level)}

                            className={`
                                rounded-lg border px-3 py-2
                                text-sm font-medium transition
                                disabled:cursor-not-allowed
                                disabled:opacity-50
                                ${
                                    hintLevel === level
                                        ? "border-blue-500 bg-blue-950/50 text-blue-400"
                                        : "border-zinc-700 bg-zinc-950 text-zinc-400 hover:border-zinc-500"
                                }
                            `}
                        >
                            {level}. {label}

                        </button>
                    ))}

                </div>

                <p className="mt-2 text-xs text-zinc-500">

                    {hintLevel === 1 &&
                        "A small clue to help you think independently."}

                    {hintLevel === 2 &&
                        "Identify a useful observation or data structure."}

                    {hintLevel === 3 &&
                        "Get guidance on the algorithmic approach."}

                </p>

            </div>

            {executionContext ? (

                <div className="mb-4 rounded-lg border border-emerald-900/60 bg-emerald-950/20 p-3">

                    <p className="text-sm font-medium text-emerald-400">
                        Execution context attached
                    </p>

                    <div className="mt-2 flex flex-wrap items-center gap-3">

                        <span className="text-xs text-zinc-400">
                            {executionContext.source === "run"
                                ? "Custom Run"
                                : "Submission"}
                        </span>

                        <span
                            className={`text-sm font-medium ${
                                executionContext.status_id === 3
                                    ? "text-green-400"
                                    : "text-red-400"
                            }`}
                        >
                            {executionContext.source === "run" &&
                            executionContext.status_id === 3
                                ? "Execution Successful"
                                : executionContext.status}
                        </span>

                        {executionContext.source === "submit" && (

                            <span className="text-xs text-zinc-400">
                                {executionContext.passed_tests}/
                                {executionContext.total_tests}
                                {" tests passed"}
                            </span>

                        )}

                    </div>

                    {executionContext.failed_test_id != null && (

                        <p className="mt-2 text-xs text-zinc-400">

                            Failed Test {executionContext.failed_test_id}

                            {executionContext.failed_test_hidden
                                ? " · Hidden"
                                : " · Public"}

                        </p>

                    )}

                    <p className="mt-2 text-xs text-zinc-500">
                        Execution evidence matches your current code.
                    </p>

                </div>

            ) : hasStaleExecutionContext ? (

                <div className="mb-4 rounded-lg border border-amber-900/60 bg-amber-950/20 p-3">

                    <p className="text-sm font-medium text-amber-400">
                        Execution context outdated
                    </p>

                    <p className="mt-1 text-xs text-zinc-400">
                        Your code has changed since the last execution.
                        Run or submit again to attach updated results.
                    </p>

                </div>

            ) : (

                <div className="mb-4 rounded-lg border border-zinc-800 bg-zinc-900 p-3">

                    <p className="text-sm text-zinc-400">
                        No execution context available
                    </p>

                    <p className="mt-1 text-xs text-zinc-500">
                        Run or submit your code to receive
                        execution-aware hints.
                    </p>

                </div>

            )}

            {hintSnapshot && !loading && (

                <div className="mt-4 flex items-center justify-between">

                    <span className="rounded-md border border-blue-900 bg-blue-950/40 px-2 py-1 text-xs text-blue-400">

                        Level {hintSnapshot.hintLevel} hint

                    </span>

                    {hintSnapshot.hintId && (

                        <span className="text-xs text-emerald-400">
                            ✓ Saved to history
                        </span>

                    )}

                </div>

            )}

            {isHintStale && !loading && (
                <div className="mt-4 rounded-lg border border-amber-900/60 bg-amber-950/20 p-3">

                    <p className="text-sm font-medium text-amber-400">
                        Hint generated for previous code
                    </p>

                    <p className="mt-1 text-xs text-zinc-400">
                        Your source code has changed since this hint
                        was requested. Ask for a new hint to analyze
                        your current implementation.
                    </p>

                </div>
            )}

            <div className="mt-4 min-h-28 whitespace-pre-wrap rounded-lg bg-zinc-950 p-4 text-sm leading-relaxed text-zinc-300">

                {loading
                    ? "Analyzing your code and generating a hint..."
                    : hint}

            </div>

            {error && (
                <div className="mt-3 rounded-lg border border-red-900 bg-red-950/30 p-3 text-sm text-red-400">
                    {error}
                </div>
            )}

            {!sessionActive && (

                <div className="mt-4 rounded-lg border border-zinc-700 bg-zinc-950 p-3">

                    <p className="text-sm text-zinc-400">
                        This practice session has ended.
                        Start a new attempt to request more hints.
                    </p>

                </div>

            )}

            <form
                onSubmit={(e) => {
                    e.preventDefault();
                    void handleSubmit();
                }}
                className="mt-4 flex gap-2"
            >

                <input
                    type="text"
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    placeholder="Ask for a hint..."
                    disabled={loading || !sessionActive}
                    className="min-w-0 flex-1 rounded-lg border border-zinc-700 bg-zinc-950 px-4 py-3 outline-none focus:border-blue-500 disabled:opacity-50"
                />

                <button
                    type="submit"
                    disabled={
                        loading ||
                        !question.trim() ||
                        !sessionActive
                    }
                    className="rounded-lg bg-blue-600 px-5 py-3 font-semibold hover:bg-blue-700 disabled:opacity-50"
                >
                    {loading ? "Thinking..." : "Get Hint"}
                </button>

            </form>

        </div>
    );
}