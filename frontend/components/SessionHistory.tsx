"use client";

import { useEffect, useState } from "react";

import {
  getSession,
  getSessionHistory,
} from "@/lib/api";

import type {
  PracticeSession,
  PracticeSessionSummary,
} from "@/lib/persistenceTypes";

import PracticeHistory from "@/components/PracticeHistory";

interface SessionHistoryProps {
  problemId: string;
  currentSessionId: string;
}

function getStatusColor(status: string) {
  switch (status) {
    case "completed":
      return "text-green-400";

    case "abandoned":
      return "text-red-400";

    case "active":
      return "text-blue-400";

    default:
      return "text-zinc-400";
  }
}

function formatDate(value: string) {
  return new Date(value).toLocaleString();
}

export default function SessionHistory({
  problemId,
  currentSessionId,
}: SessionHistoryProps) {
  const [expanded, setExpanded] = useState(false);

  return (
    <section className="rounded-xl border border-zinc-800 bg-zinc-900 p-5">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold">
          Previous Attempts
        </h2>

        <button
          type="button"
          onClick={() => setExpanded((prev) => !prev)}
          aria-expanded={expanded}
          className="rounded-lg bg-zinc-800 px-4 py-2 text-sm hover:bg-zinc-700"
        >
          {expanded ? "Hide Attempts" : "View Attempts"}
        </button>
      </div>

      {expanded && (
        <SessionList
          problemId={problemId}
          currentSessionId={currentSessionId}
        />
      )}
    </section>
  );
}

function SessionList({
  problemId,
  currentSessionId,
}: SessionHistoryProps) {
  const [sessions, setSessions] = useState<
    PracticeSessionSummary[]
  >([]);

  const [selectedId, setSelectedId] =
    useState<string | null>(null);

  const [loading, setLoading] = useState(true);

  const [error, setError] =
    useState<string | null>(null);

  const [hasMore, setHasMore] = useState(false);
  const [loadingMore, setLoadingMore] = useState(false);
  const [offset, setOffset] = useState(0);

  useEffect(() => {
    let cancelled = false;

    async function loadSessions() {
      try {
        const data = await getSessionHistory(
          problemId,
          undefined,
          11,
          0
        );

        if (cancelled) return;

        setSessions(
          data
            .slice(0, 10)
            .filter((item) => item.id !== currentSessionId)
        );

        setHasMore(data.length > 10);
        setOffset(10);
      } catch (err) {
        if (cancelled) return;

        setError(
          err instanceof Error
            ? err.message
            : "Failed to load previous attempts."
        );
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    void loadSessions();

    return () => {
      cancelled = true;
    };
  }, [problemId, currentSessionId]);

  async function loadMore() {
    if (loadingMore) return;

    setLoadingMore(true);
    setError(null);

    try {
      const data = await getSessionHistory(
        problemId,
        undefined,
        11,
        offset
      );

      const nextSessions = data
        .slice(0, 10)
        .filter((item) => item.id !== currentSessionId);

      setSessions((prev) => [
        ...prev,
        ...nextSessions.filter(
          (item) => !prev.some((old) => old.id === item.id)
        ),
      ]);

      setHasMore(data.length > 10);
      setOffset((prev) => prev + 10);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Failed to load more attempts."
      );
    } finally {
      setLoadingMore(false);
    }
  }

  if (loading) {
    return (
      <p className="mt-4 text-sm text-zinc-400">
        Loading previous attempts...
      </p>
    );
  }

  return (
    <div className="mt-4 space-y-3">
      {error && (
        <p className="text-sm text-red-400">
          {error}
        </p>
      )}

      {!error && sessions.length === 0 && !hasMore && (
        <p className="py-4 text-center text-sm text-zinc-500">
          No previous attempts yet.
        </p>
      )}

      {sessions.map((session) => (
        <div
          key={session.id}
          className="rounded-lg border border-zinc-800 bg-zinc-950 p-4"
        >
          <div className="flex flex-wrap items-center gap-4">
            <span
              className={`text-sm font-semibold capitalize ${
                getStatusColor(session.status)
              }`}
            >
              {session.status}
            </span>

            <span className="text-sm text-zinc-400">
              {session.language.toUpperCase()}
            </span>

            <span className="text-xs text-zinc-500">
              Started {formatDate(session.started_at)}
            </span>

            {session.completed_at && (
              <span className="text-xs text-zinc-500">
                Completed {formatDate(session.completed_at)}
              </span>
            )}

            <button
              type="button"
              aria-expanded={selectedId === session.id}
              onClick={() =>
                setSelectedId((prev) =>
                  prev === session.id ? null : session.id
                )
              }
              className="ml-auto text-sm text-blue-400 hover:text-blue-300"
            >
              {selectedId === session.id
                ? "Close Review"
                : "Review Attempt"}
            </button>
          </div>

          {selectedId === session.id && (
            <SessionReview sessionId={session.id} />
          )}
        </div>
      ))}

      {hasMore && (
        <button
          type="button"
          disabled={loadingMore}
          onClick={() => void loadMore()}
          className="rounded-lg bg-zinc-800 px-4 py-2 text-sm disabled:opacity-50"
        >
          {loadingMore ? "Loading..." : "Load More"}
        </button>
      )}
    </div>
  );
}

interface SessionReviewProps {
  sessionId: string;
}

function SessionReview({
  sessionId,
}: SessionReviewProps) {
  const [session, setSession] =
    useState<PracticeSession | null>(null);

  const [error, setError] =
    useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function loadSession() {
      try {
        const data = await getSession(sessionId);

        if (!cancelled) {
          setSession(data);
        }
      } catch (err) {
        if (cancelled) return;

        setError(
          err instanceof Error
            ? err.message
            : "Failed to retrieve this attempt."
        );
      }
    }

    void loadSession();

    return () => {
      cancelled = true;
    };
  }, [sessionId]);

  if (error) {
    return (
      <p className="mt-4 text-sm text-red-400">
        {error}
      </p>
    );
  }

  if (!session) {
    return (
      <p className="mt-4 text-sm text-zinc-400">
        Loading attempt...
      </p>
    );
  }

  return (
    <div className="mt-5 space-y-4">
      <div>
        <h3 className="mb-2 text-sm font-medium text-zinc-300">
          Last Saved Code · Read Only
        </h3>

        <pre className="max-h-96 overflow-auto rounded-lg bg-black p-4 font-mono text-sm text-zinc-300">
          <code>
            {session.current_code || "// No saved code"}
          </code>
        </pre>
      </div>

      <PracticeHistory
        key={session.id}
        sessionId={session.id}
      />
    </div>
  );
}