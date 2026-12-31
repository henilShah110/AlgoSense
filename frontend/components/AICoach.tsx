"use client";

import { useEffect, useRef, useState } from "react";
import CoachingCard from "@/components/CoachingCard";
import { getHint, getHintHistory, getHintDetail, type ExecutionContext } from "@/lib/api";
import type { CoachingResponse, HintLevel, HintSummary, RetrievalMetadata } from "@/lib/persistenceTypes";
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
    hintLevel: number;
    requestedLevel: number;
    code: string;
    hint: string;
    coaching?: CoachingResponse | null;
    fallback?: boolean | null;
    retrieval?: RetrievalMetadata | null;
}

const LEVELS = [
    { level: 1, label: "Nudge", description: "A small conceptual clue." },
    { level: 2, label: "Direction", description: "A useful observation or direction." },
    { level: 3, label: "Approach", description: "Guidance on the algorithmic approach." },
    { level: 4, label: "Implementation", description: "Targeted implementation guidance." },
    { level: 5, label: "Walkthrough", description: "A detailed conceptual explanation, without complete code." },
] as const;

function getHighestDelivered(rows: HintSummary[]): number {
    return rows.reduce((highest, row) => {
        if (row.guardrail_fallback === true || row.hint_level < 1 || row.hint_level > 5) {
            return highest;
        }
        return Math.max(highest, row.hint_level);
    }, 0);
}

export default function AICoach({
    problem,
    code,
    sessionId,
    sessionActive,
    onHintSaved,
    executionContext,
    hasStaleExecutionContext,
}: AICoachProps) {
    const [question, setQuestion] = useState("");
    const [hintLevel, setHintLevel] = useState<HintLevel>(1);
    const [highestDelivered, setHighestDelivered] = useState(0);
    const [hintSnapshot, setHintSnapshot] = useState<HintSnapshot | null>(null);
    const [historyReady, setHistoryReady] = useState(false);
    const [historyError, setHistoryError] = useState("");
    const [historyRetry, setHistoryRetry] = useState(0);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const controllerRef = useRef<AbortController | null>(null);
    const pendingRef = useRef(false);

    const maxAllowed = Math.min(5, highestDelivered + 1);
    const isHintStale = hintSnapshot !== null && (
        hintSnapshot.problemId !== problem.id ||
        hintSnapshot.sessionId !== sessionId ||
        hintSnapshot.code !== code
    );

    // The parent keys this component by session ID. Restore progression and
    // the most recent hint before allowing another request.
    useEffect(() => {
        const controller = new AbortController();
        controllerRef.current = controller;
        const signal = controller.signal;

        async function restore() {
            try {
                const pageSize = 100;
                let offset = 0;
                let highest = 0;
                let latest: HintSummary | undefined;
                while (!signal.aborted) {
                    const rows = await getHintHistory(sessionId, pageSize, offset, signal);
                    if (signal.aborted) return;
                    latest ??= rows[0];
                    highest = Math.max(highest, getHighestDelivered(rows));
                    if (rows.length < pageSize || highest === 5) break;
                    offset += pageSize;
                }

                const detail = latest
                    ? await getHintDetail(latest.id, signal)
                    : null;
                if (signal.aborted) return;

                setHighestDelivered(highest);
                setHintLevel(Math.min(5, highest + 1) as HintLevel);
                setHintSnapshot(detail ? {
                    problemId: problem.id,
                    sessionId,
                    hintId: detail.id,
                    hintLevel: detail.hint_level,
                    requestedLevel: detail.requested_hint_level ?? detail.hint_level,
                    code: detail.code_snapshot,
                    hint: detail.hint_content,
                    coaching: detail.coaching_metadata,
                    fallback: detail.guardrail_fallback,
                    retrieval: detail.retrieval_metadata,
                } : null);
                setHistoryError("");
                setHistoryReady(true);
            } catch (err) {
                if (signal.aborted) return;
                setHistoryError(err instanceof Error ? err.message : "Unable to restore coaching history.");
            }
        }
        void restore();
        return () => {
            controller.abort();
            if (controllerRef.current === controller) controllerRef.current = null;
        };
    }, [sessionId, problem.id, historyRetry]);

    async function handleSubmit() {
        const signal = controllerRef.current?.signal;
        if (!question.trim() || pendingRef.current || !sessionActive || !historyReady ||
            !signal || signal.aborted || hintLevel > maxAllowed) return;

        pendingRef.current = true;
        setLoading(true);
        setError("");
        const requestedCode = code;
        const requestedLevel = hintLevel;
        const requestedQuestion = question.trim();

        try {
            const problemContext = [
                problem.title,
                problem.statement,
                "Examples:",
                ...problem.examples,
                "Constraints:",
                ...problem.constraints,
            ].join("\n");

            const response = await getHint({
                problem_statement: problemContext,
                problem_id: problem.id,
                session_id: sessionId,
                code: requestedCode,
                question: requestedQuestion,
                hint_level: requestedLevel,
                execution_context: executionContext,
                structured: true,
            }, signal);
            if (signal.aborted) return;

            if (response.hint_id) onHintSaved(response.hint_id);

            if (!response.coaching || response.effective_hint_level == null ||
                typeof response.guardrail_fallback !== "boolean") {
                throw new Error("Structured coaching is unavailable. Verify that the v0.4 backend is running.");
            }

            const effective = response.effective_hint_level;
            if (effective < 1 || effective > 5 || !Number.isInteger(effective)) {
                throw new Error("The server returned an invalid assistance level.");
            }

            setHintSnapshot({
                problemId: problem.id,
                sessionId,
                hintId: response.hint_id ?? null,
                hintLevel: effective,
                requestedLevel: response.requested_hint_level ?? requestedLevel,
                code: requestedCode,
                hint: response.hint,
                coaching: response.coaching,
                fallback: response.guardrail_fallback,
                retrieval: response.retrieval,
            });

            // Never advance on a fallback or an unpersisted response.
            if (!response.guardrail_fallback && response.hint_id) {
                setHighestDelivered((previous) => Math.max(previous, effective));
            }
            // Keep the current selection; the next level is now available.
            setHintLevel(effective);
            setQuestion("");
        } catch (err) {
            if (!signal.aborted) {
                setError(err instanceof Error ? err.message : "Failed to generate hint.");
            }
        } finally {
            pendingRef.current = false;
            if (!signal.aborted) setLoading(false);
        }
    }

    return (
        <section className="rounded-lg border border-zinc-800 bg-zinc-900 p-4">
            <h2 className="text-lg font-bold text-blue-400">AlgoSense AI Coach</h2>
            <div className="my-4 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                    <p className="text-sm font-medium text-zinc-300">Assistance level</p>
                    <p className="text-xs text-zinc-400">
                        {historyReady ? `${maxAllowed} of 5 levels available` : "Restoring progress"}
                    </p>
                </div>
                <div className="grid grid-cols-2 gap-2 sm:grid-cols-5">
                    {LEVELS.map(({ level, label, description }) => {
                        const locked = level > maxAllowed || !historyReady;
                        const selected = hintLevel === level;
                        return (
                            <button
                                key={level}
                                type="button"
                                title={description}
                                disabled={locked || loading || !sessionActive}
                                aria-pressed={selected}
                                onClick={() => setHintLevel(level)}
                                className={`min-w-0 rounded-lg border px-2 py-3 text-sm transition disabled:cursor-not-allowed disabled:opacity-50 ${
                                    selected
                                        ? "border-blue-500 bg-blue-950/50 text-blue-300"
                                        : "border-zinc-700 bg-zinc-950 text-zinc-300 hover:border-zinc-500"
                                }`}
                            >
                                <span className="block font-semibold">{level}. {label}</span>
                                <span className="mt-1 block text-xs text-zinc-400">
                                    {locked ? "Locked" : level <= highestDelivered ? "Delivered" : "Available"}
                                </span>
                            </button>
                        );
                    })}
                </div>
                {historyReady && (
                    <p className="text-xs text-zinc-400">
                        {LEVELS[hintLevel - 1].description} Successfully delivered hints unlock further assistance.
                    </p>
                )}
                {historyError && (
                    <div role="alert" className="rounded-lg border border-red-900 p-3 text-sm text-red-300">
                        {historyError}
                        <button type="button" className="ml-3 text-blue-300 underline" onClick={() => {
                            setHistoryError("");
                            setHistoryRetry((n) => n + 1);
                        }}>Retry history</button>
                    </div>
                )}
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
                <div className="mt-4 flex flex-wrap items-center justify-between gap-2">
                    <span className="rounded-md border border-blue-900 bg-blue-950/40 px-2 py-1 text-xs text-blue-300">
                        Level {hintSnapshot.hintLevel} {hintSnapshot.fallback ? "fallback" : "hint"}
                    </span>
                    {hintSnapshot.hintId && (
                        <span className="text-xs text-emerald-400">Saved to history</span>
                    )}
                    {hintSnapshot.requestedLevel !== hintSnapshot.hintLevel && (
                        <span className="text-xs text-zinc-400">
                            Requested level {hintSnapshot.requestedLevel}; response at level {hintSnapshot.hintLevel}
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

            <div className="mt-4 min-h-28 rounded-lg bg-zinc-950 p-4 text-sm leading-relaxed text-zinc-300">
                {loading ? (
                    <p role="status">Analyzing your code and generating a hint...</p>
                ) : hintSnapshot ? (
                    <CoachingCard
                        hint={hintSnapshot.hint}
                        coaching={hintSnapshot.coaching}
                        fallback={hintSnapshot.fallback}
                        retrieval={hintSnapshot.retrieval}
                    />
                ) : (
                    <p className="text-zinc-400">
                        {historyReady ? "Ask a question to begin coaching." : "Loading saved coaching history..."}
                    </p>
                )}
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
                className="mt-4 flex flex-wrap gap-2"
            >

                <input
                    type="text"
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    aria-label="Question for the AI coach"
                    placeholder="Ask for a hint..."
                    disabled={loading || !historyReady || !sessionActive}
                    className="min-w-0 flex-1 rounded-lg border border-zinc-700 bg-zinc-950 px-4 py-3 outline-none focus:border-blue-500 disabled:opacity-50"
                />

                <button
                    type="submit"
                    disabled={
                        loading ||
                        !historyReady ||
                        !question.trim() ||
                        !sessionActive
                    }
                    className="rounded-lg bg-blue-600 px-5 py-3 font-semibold hover:bg-blue-700 disabled:opacity-50"
                >
                    {loading ? "Thinking..." : "Get Hint"}
                </button>

            </form>

        </section>
    );
}