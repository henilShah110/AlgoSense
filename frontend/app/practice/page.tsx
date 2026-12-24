"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import ProblemPanel from "@/components/ProblemPanel";
import CodeEditor from "@/components/CodeEditor";
import AICoach from "@/components/AICoach";
import PracticeHistory from "@/components/PracticeHistory";
import SessionHistory from "@/components/SessionHistory";
import ExecutionPanel from "@/components/ExecutionPanel";
import {
    getProblem,
    startSession,
    abandonSession,
    ApiError,
    type ExecutionSnapshot,
} from "@/lib/api";
import {
    adaptProblem,
    type Problem,
} from "@/lib/problems";
import type {
    PracticeSession,
} from "@/lib/persistenceTypes";
import {
    useCodeAutosave,
} from "@/hooks/useCodeAutosave";

const DEFAULT_CODE = `#include <bits/stdc++.h>
using namespace std;

int main() {
    // Write your solution here

    return 0;
}
`;

export default function PracticePage() {

    const [code, setCode] = useState(DEFAULT_CODE);

    const [executionSnapshot, setExecutionSnapshot] =
        useState<ExecutionSnapshot | null>(null);

    const [problem, setProblem] =
        useState<Problem | null>(null);

    const [session, setSession] =
        useState<PracticeSession | null>(null);

    const [submissionInProgress, setSubmissionInProgress] = useState(false);

    const [workspaceError, setWorkspaceError] =
        useState<string | null>(null);

    const [retryCount, setRetryCount] =
        useState(0);

    const [latestHintId, setLatestHintId] =
        useState<string | null>(null);

    const [sessionActionInProgress, setSessionActionInProgress] =
        useState(false);

    const [sessionActionError, setSessionActionError] =
        useState<string | null>(null);

    const problemId = "1";
    const {
        saveStatus,
        saveError,
        saveNow,
        markCodeChanged,
    } = useCodeAutosave({
        session,
        code,
        delay: 1000,
    });

    useEffect(() => {

        const controller = new AbortController();

        async function initializeWorkspace() {

            try {

                // Step 1: Retrieve the problem.

                const problemResponse =
                    await getProblem(
                        problemId,
                        controller.signal
                    );

                if (controller.signal.aborted) {
                    return;
                }

                // Step 2: Convert API response
                // into the frontend problem format.

                const loadedProblem =
                    adaptProblem(problemResponse);

                // Step 3: Start or resume a session.

                const sessionResponse =
                    await startSession(
                        {
                            problem_id: problemResponse.id,
                            initial_code: DEFAULT_CODE,
                            language: "cpp",
                        },
                        controller.signal
                    );

                if (controller.signal.aborted) {
                    return;
                }

                const loadedSession =
                    sessionResponse.session;

                // Step 4: Initialize workspace state.

                setProblem(loadedProblem);

                setSession(loadedSession);

                setCode(loadedSession.current_code);

                setExecutionSnapshot(null);

                setLatestHintId(null);

                setSubmissionInProgress(false);

                setSessionActionInProgress(false);

                setSessionActionError(null);

                setWorkspaceError(null);

            } catch (error: unknown) {

                if (controller.signal.aborted) {
                    return;
                }

                if (error instanceof ApiError) {

                    if (error.status === 404) {

                        setWorkspaceError(
                            "The requested problem was not found."
                        );

                    } else {

                        setWorkspaceError(
                            error.message
                        );
                    }

                } else {

                    setWorkspaceError(
                        "Unable to initialize the practice workspace. Please try again."
                    );

                    console.error(
                        "Workspace initialization failed:",
                        error
                    );
                }
            }
        }

        void initializeWorkspace();

        return () => {
            controller.abort();
        };

    }, [problemId, retryCount]);

    if (workspaceError !== null) {

        return (
            <main className="flex min-h-screen items-center justify-center bg-zinc-950 px-6 text-white">

                <div className="w-full max-w-md rounded-xl border border-red-900/50 bg-zinc-900 p-8 text-center">

                    <h1 className="text-xl font-semibold text-red-400">
                        Failed to initialize workspace
                    </h1>

                    <p className="mt-3 text-sm text-zinc-400">
                        {workspaceError}
                    </p>

                    <button
                        type="button"
                        onClick={() => {
                            setWorkspaceError(null);
                            setProblem(null);
                            setSession(null);
                            setExecutionSnapshot(null);
                            setRetryCount(
                                (previous) => previous + 1
                            );
                        }}
                        className="mt-6 rounded-lg bg-blue-600 px-5 py-2 text-sm font-medium text-white transition hover:bg-blue-500"
                    >
                        Retry
                    </button>

                    <div className="mt-5">

                        <Link
                            href="/"
                            className="text-sm text-zinc-400 hover:text-white"
                        >
                            Return to home
                        </Link>

                    </div>

                </div>

            </main>
        );
    }

    if (problem === null || session === null) {

        return (
            <main className="flex min-h-screen items-center justify-center bg-zinc-950 text-white">

                <div className="flex flex-col items-center gap-4">

                    <div
                        className="h-9 w-9 animate-spin rounded-full border-4 border-zinc-700 border-t-blue-500"
                    />

                    <p
                        role="status"
                        className="text-sm text-zinc-400"
                    >
                        Loading practice workspace...
                    </p>

                </div>

            </main>
        );
    }

    const sessionActive =
        session.status === "active";

    const codeSaved =
        saveStatus === "idle" ||
        saveStatus === "saved";

    const canSubmit =
        sessionActive &&
        !submissionInProgress &&
        !sessionActionInProgress &&
        codeSaved;

    const canAbandon =
        sessionActive &&
        !submissionInProgress &&
        !sessionActionInProgress &&
        codeSaved;

    const editorReadOnly =
        !sessionActive ||
        submissionInProgress ||
        sessionActionInProgress;
        
    const matchingExecutionContext =
        executionSnapshot !== null &&
        executionSnapshot.problemId === problem.id &&
        executionSnapshot.sessionId === session.id &&
        executionSnapshot.code === code
            ? executionSnapshot.context
            : null;


    const hasStaleExecutionContext =
        executionSnapshot !== null &&
        matchingExecutionContext === null;

    async function handleAbandonSession() {

        if (!session || !canAbandon) {
            return;
        }

        const confirmed = window.confirm(
            "Abandon this practice session?\n\n" +
            "Your saved code, submissions and AI hints " +
            "will remain available in Previous Attempts. " +
            "You cannot continue this attempt after abandoning it."
        );

        if (!confirmed) {
            return;
        }

        const sessionId = session.id;

        setSessionActionInProgress(true);
        setSessionActionError(null);

        try {

            await abandonSession(sessionId);

            setSession((previousSession) => {

                if (
                    previousSession === null ||
                    previousSession.id !== sessionId
                ) {
                    return previousSession;
                }

                return {
                    ...previousSession,
                    status: "abandoned",
                    current_code: code,
                };
            });

        } catch (error: unknown) {

            setSessionActionError(
                error instanceof ApiError
                    ? error.message
                    : "Unable to abandon the session. Please try again."
            );

        } finally {

            setSessionActionInProgress(false);

        }
    }

    function handleNewAttempt() {

        if (
            !session ||
            sessionActive ||
            sessionActionInProgress ||
            submissionInProgress
        ) {
            return;
        }

        setSessionActionError(null);

        setExecutionSnapshot(null);

        setLatestHintId(null);

        setCode(DEFAULT_CODE);

        setSession(null);

        setRetryCount(
            (previous) => previous + 1
        );
    }

    function handleSessionCompleted(
        completedSessionId: string
    ) {

        setSession((previousSession) => {

            if (
                previousSession === null ||
                previousSession.id !== completedSessionId
            ) {
                return previousSession;
            }

            return {
                ...previousSession,
                status: "completed",
            };
        });
    }

    return (
        <main className="min-h-screen bg-zinc-950 text-white">

            <header className="flex items-center justify-between border-b border-zinc-800 px-6 py-4">

                <Link
                    href="/"
                    className="text-2xl font-bold text-blue-400"
                >
                    AlgoSense
                </Link>

                <div className="flex items-center gap-4">

                    <span className="hidden text-sm text-zinc-400 sm:inline">
                        Practice Workspace
                    </span>

                    <div
                        className="flex items-center gap-2 text-xs"
                        aria-live="polite"
                    >

                        {saveStatus === "idle" && (
                            <span className="text-zinc-500">
                                Ready
                            </span>
                        )}

                        {saveStatus === "unsaved" && (
                            <span className="text-amber-400">
                                Unsaved changes
                            </span>
                        )}

                        {saveStatus === "saving" && (
                            <span className="flex items-center gap-2 text-zinc-400">

                                <span
                                    className="h-3 w-3 animate-spin rounded-full border-2 border-zinc-600 border-t-blue-400"
                                />

                                Saving...

                            </span>
                        )}

                        {saveStatus === "saved" && (
                            <span className="text-emerald-400">
                                Saved
                            </span>
                        )}

                        {saveStatus === "error" && (
                            <div className="flex items-center gap-2">

                                <span
                                    className="text-red-400"
                                    title={saveError ?? undefined}
                                >
                                    Save failed
                                </span>

                                <button
                                    type="button"
                                    onClick={() => void saveNow()}
                                    className="font-medium text-blue-400 hover:text-blue-300"
                                >
                                    Retry
                                </button>

                            </div>
                        )}

                    </div>

                    <div
                        className={`
                            flex items-center gap-2
                            rounded-full border px-3 py-1
                            text-xs font-medium
                            ${
                                session.status === "active"
                                    ? "border-emerald-800 bg-emerald-950/50 text-emerald-400"
                                    : session.status === "completed"
                                    ? "border-blue-800 bg-blue-950/50 text-blue-400"
                                    : "border-zinc-700 bg-zinc-900 text-zinc-400"
                            }
                        `}
                    >

                        <span
                            className={`
                                h-2 w-2 rounded-full
                                ${
                                    session.status === "active"
                                        ? "bg-emerald-400"
                                        : session.status === "completed"
                                        ? "bg-blue-400"
                                        : "bg-zinc-400"
                                }
                            `}
                        />

                        {session.status === "active" &&
                            "Session active"}

                        {session.status === "completed" &&
                            "Completed"}

                        {session.status === "abandoned" &&
                            "Abandoned"}

                    </div>

                </div>

            </header>

            <div className="mx-4 mt-4 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-zinc-800 bg-zinc-900 px-5 py-3">

                <div>

                    <h2 className="text-sm font-medium text-zinc-200">
                        Practice Session
                    </h2>

                    <p className="mt-1 text-xs text-zinc-500">
                        Started {new Date(
                            session.started_at
                        ).toLocaleString()}
                    </p>

                </div>

                {sessionActive ? (

                    <button
                        type="button"
                        onClick={() => void handleAbandonSession()}
                        disabled={!canAbandon}
                        className="rounded-lg border border-red-900 bg-red-950/30 px-4 py-2 text-sm font-medium text-red-400 transition hover:bg-red-950/60 disabled:cursor-not-allowed disabled:opacity-40"
                    >
                        {sessionActionInProgress
                            ? "Abandoning..."
                            : "Abandon Session"}
                    </button>

                ) : (

                    <button
                        type="button"
                        onClick={handleNewAttempt}
                        disabled={
                            sessionActionInProgress ||
                            submissionInProgress
                        }
                        className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-40"
                    >
                        Start New Attempt
                    </button>

                )}

            </div>

            {sessionActionError && (

                <div
                    role="alert"
                    className="mx-4 mt-4 rounded-lg border border-red-900 bg-red-950/30 px-5 py-3 text-sm text-red-400"
                >
                    {sessionActionError}
                </div>

            )}

            {session.status === "abandoned" && (

                <div className="mx-4 mt-4 rounded-xl border border-amber-800/60 bg-amber-950/30 px-5 py-4">

                    <h2 className="font-semibold text-amber-400">
                        Practice session abandoned
                    </h2>

                    <p className="mt-1 text-sm text-zinc-400">
                        Your saved code, submissions and AI hints
                        have been preserved. You can review this
                        attempt or start a new one.
                    </p>

                </div>

            )}

            {session.status === "completed" && (

                <div className="mx-4 mt-4 rounded-xl border border-emerald-800/60 bg-emerald-950/30 px-5 py-4">

                    <h2 className="font-semibold text-emerald-400">
                        Problem solved successfully!
                    </h2>

                    <p className="mt-1 text-sm text-zinc-400">
                        Your solution has passed all test cases.
                        This practice session is complete and
                        your submission has been saved.
                    </p>

                </div>
            )}

            {sessionActive &&
                !submissionInProgress &&
                (
                    saveStatus === "unsaved" ||
                    saveStatus === "saving"
                ) && (

                    <div className="mx-4 mt-4 rounded-lg border border-zinc-800 bg-zinc-900 px-4 py-2">

                        <p className="text-xs text-zinc-400">
                            Submission and session abandonment will be
                            available once your latest changes are saved.
                        </p>

                    </div>
                )
            }

            <div className="grid grid-cols-1 gap-4 p-4 lg:grid-cols-2">

                <div className="h-[75vh] min-h-0 overflow-y-auto">
                    <ProblemPanel
                        problem={problem}
                    />
                </div>

                <CodeEditor
                    code={code}

                    readOnly={editorReadOnly}

                    onCodeChange={(newCode) => {

                        if (editorReadOnly) {
                            return;
                        }

                        setCode(newCode);

                        markCodeChanged(newCode);
                    }}
                />

                <div className="lg:col-span-2">
                    <ExecutionPanel
                        key={session.id}

                        code={code}

                        problemId={problem.id}

                        sessionId={session.id}

                        sessionActive={
                            sessionActive &&
                            !sessionActionInProgress
                        }

                        canSubmit={canSubmit}

                        onSubmittingChange={
                            setSubmissionInProgress
                        }

                        onSessionCompleted={
                            handleSessionCompleted
                        }

                        onExecutionComplete={
                            setExecutionSnapshot
                        }
                    />
                </div>

                <div className="lg:col-span-2">

                    <AICoach
                        key={session.id}
                        problem={problem}
                        code={code}
                        sessionId={session.id}
                        sessionActive={
                            sessionActive &&
                            !sessionActionInProgress
                        }
                        onHintSaved={setLatestHintId}
                        executionContext={matchingExecutionContext}
                        hasStaleExecutionContext={hasStaleExecutionContext}
                    />

                </div>

                <div className="lg:col-span-2">
                    <PracticeHistory
                        key={session.id}
                        sessionId={session.id}
                        latestSubmissionId={executionSnapshot?.submissionId}
                        latestHintId={latestHintId}
                    />
                </div>
                <div className="lg:col-span-2">
                    <SessionHistory
                        key={session.id}
                        problemId={problemId}
                        currentSessionId={session.id}
                    />
                </div>

            </div>

        </main>
    );
}

