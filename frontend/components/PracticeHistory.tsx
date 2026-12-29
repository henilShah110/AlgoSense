"use client";

import { useEffect, useState } from "react";
import CoachingCard from "@/components/CoachingCard";

import {
  getSubmissions,
  getSubmission,
  getHintHistory,
  getHintDetail,
} from "@/lib/api";

import type {
  SubmissionSummary,
  HintSummary,
} from "@/lib/persistenceTypes";

interface PracticeHistoryProps {
  sessionId: string;
  latestSubmissionId?: string | null;
  latestHintId?: string | null;
}

type HistoryTab = "submissions" | "hints";

const PAGE_SIZE = 5;

function formatDate(value: string) {
  return new Date(value).toLocaleString();
}

function getVerdictColor(verdict: string) {
  switch (verdict) {
    case "Accepted":
      return "text-green-400";

    case "Wrong Answer":
      return "text-red-400";

    case "Executed":
      return "text-blue-400";

    default:
      return "text-yellow-400";
  }
}

export default function PracticeHistory({
  sessionId,
  latestSubmissionId,
  latestHintId,
}: PracticeHistoryProps) {
  const [tab, setTab] = useState<HistoryTab>("submissions");
  const [refreshCount, setRefreshCount] = useState(0);

  const latestId =
    tab === "submissions" ? latestSubmissionId : latestHintId;

  return (
    <section className="rounded-xl border border-zinc-800 bg-zinc-900 p-5">
      <h2 className="mb-4 text-lg font-semibold">
        Practice History
      </h2>

      <div className="mb-4 flex flex-wrap items-center gap-3">
        <button
          type="button"
          onClick={() => setTab("submissions")}
          className={`rounded-lg px-4 py-2 text-sm ${
            tab === "submissions"
              ? "bg-blue-600 text-white"
              : "bg-zinc-800 text-zinc-400"
          }`}
        >
          Submissions
        </button>

        <button
          type="button"
          onClick={() => setTab("hints")}
          className={`rounded-lg px-4 py-2 text-sm ${
            tab === "hints"
              ? "bg-blue-600 text-white"
              : "bg-zinc-800 text-zinc-400"
          }`}
        >
          AI Hints
        </button>

        <button
          type="button"
          onClick={() => setRefreshCount((prev) => prev + 1)}
          className="ml-auto rounded-lg bg-zinc-800 px-4 py-2 text-sm hover:bg-zinc-700"
        >
          Refresh
        </button>
      </div>

      <HistoryList
        key={`${sessionId}-${tab}-${latestId}-${refreshCount}`}
        sessionId={sessionId}
        tab={tab}
      />
    </section>
  );
}

interface HistoryListProps {
  sessionId: string;
  tab: HistoryTab;
}

function HistoryList({
  sessionId,
  tab,
}: HistoryListProps) {
  const [page, setPage] = useState(0);

  return (
    <HistoryPage
      key={page}
      sessionId={sessionId}
      tab={tab}
      page={page}
      onPageChange={setPage}
    />
  );
}

interface HistoryPageProps extends HistoryListProps {
  page: number;
  onPageChange: (page: number) => void;
}

function HistoryPage({
  sessionId,
  tab,
  page,
  onPageChange,
}: HistoryPageProps) {
  const [submissions, setSubmissions] = useState<
    SubmissionSummary[]
  >([]);

  const [hints, setHints] = useState<HintSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [hasNext, setHasNext] = useState(false);

  const [expandedId, setExpandedId] = useState<
    string | null
  >(null);

  useEffect(() => {
    let cancelled = false;

    async function loadHistory() {
      try {
        const offset = page * PAGE_SIZE;

        if (tab === "submissions") {
          const data = await getSubmissions({
            session_id: sessionId,
            limit: PAGE_SIZE + 1,
            offset,
          });

          if (cancelled) return;

          setSubmissions(data.slice(0, PAGE_SIZE));
          setHasNext(data.length > PAGE_SIZE);
        } else {
          const data = await getHintHistory(
            sessionId,
            PAGE_SIZE + 1,
            offset
          );

          if (cancelled) return;

          setHints(data.slice(0, PAGE_SIZE));
          setHasNext(data.length > PAGE_SIZE);
        }
      } catch (err) {
        if (cancelled) return;

        setError(
          err instanceof Error
            ? err.message
            : "Failed to load practice history."
        );
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    void loadHistory();

    return () => {
      cancelled = true;
    };
  }, [sessionId, tab, page]);

  function toggleCode(id: string) {
    setExpandedId((prev) => (prev === id ? null : id));
  }

  if (loading) {
    return (
      <p className="py-4 text-sm text-zinc-400">
        Loading history...
      </p>
    );
  }

  if (error) {
    return (
      <p className="py-4 text-sm text-red-400">
        {error}
      </p>
    );
  }

  const isEmpty =
    tab === "submissions"
      ? submissions.length === 0
      : hints.length === 0;

  return (
    <div className="space-y-3">
      {isEmpty && (
        <p className="py-6 text-center text-sm text-zinc-500">
          {tab === "submissions"
            ? "No submissions yet."
            : "No AI hints requested yet."}
        </p>
      )}

      {tab === "submissions" &&
        submissions.map((submission) => (
          <div
            key={submission.id}
            className="rounded-lg border border-zinc-800 bg-zinc-950 p-4"
          >
            <div className="flex flex-wrap items-center gap-4 text-sm">
              <span className="font-medium uppercase text-zinc-400">
                {submission.execution_type}
              </span>

              <span
                className={`font-semibold ${getVerdictColor(
                  submission.verdict
                )}`}
              >
                {submission.verdict}
              </span>

              <span className="text-zinc-400">
                {submission.passed_test_cases}/
                {submission.total_test_cases} tests
              </span>

              <span className="text-zinc-400">
                {submission.execution_time_ms != null
                  ? `${submission.execution_time_ms} ms`
                  : "—"}
              </span>

              <span className="text-zinc-400">
                {submission.memory_used_kb != null
                  ? `${submission.memory_used_kb} KB`
                  : "—"}
              </span>

              <span className="text-xs text-zinc-500">
                {formatDate(submission.created_at)}
              </span>

              <button
                type="button"
                onClick={() => toggleCode(submission.id)}
                aria-expanded={expandedId === submission.id}
                className="ml-auto text-blue-400 hover:text-blue-300"
              >
                {expandedId === submission.id
                  ? "Hide Code"
                  : "View Code"}
              </button>
            </div>

            {expandedId === submission.id && (
              <HistoricalCode
                id={submission.id}
                tab="submissions"
              />
            )}
          </div>
        ))}

      {tab === "hints" &&
        hints.map((hint) => (
          <div
            key={hint.id}
            className="rounded-lg border border-zinc-800 bg-zinc-950 p-4"
          >
            <div className="flex flex-wrap items-center gap-4 text-sm">
              <span className="rounded-md bg-purple-950 px-3 py-1 text-purple-300">
                Level {hint.hint_level}
              </span>

              <span className="text-zinc-400">
                {hint.model_name ?? "Unknown model"}
              </span>

              <span className="text-xs text-zinc-500">
                {formatDate(hint.created_at)}
              </span>

              <button
                type="button"
                onClick={() => toggleCode(hint.id)}
                aria-expanded={expandedId === hint.id}
                className="ml-auto text-blue-400 hover:text-blue-300"
              >
                {expandedId === hint.id
                  ? "Hide Code"
                  : "View Code Snapshot"}
              </button>
            </div>

            {hint.requested_hint_level != null &&
              hint.requested_hint_level !== hint.hint_level && (
                <p className="mt-2 text-xs text-zinc-400">
                  Requested level {hint.requested_hint_level}; delivered level {hint.hint_level}
                </p>
              )}
            <div className="mt-3">
              <CoachingCard
                hint={hint.hint_content}
                coaching={hint.coaching_metadata}
                fallback={hint.guardrail_fallback}
                retrieval={hint.retrieval_metadata}
              />
            </div>

            {expandedId === hint.id && (
              <HistoricalCode
                id={hint.id}
                tab="hints"
              />
            )}
          </div>
        ))}

      {(page > 0 || hasNext) && (
        <div className="flex items-center justify-center gap-4 pt-3">
          <button
            type="button"
            disabled={page === 0}
            onClick={() => onPageChange(page - 1)}
            className="rounded-lg bg-zinc-800 px-4 py-2 text-sm disabled:opacity-40"
          >
            Previous
          </button>

          <span className="text-sm text-zinc-400">
            Page {page + 1}
          </span>

          <button
            type="button"
            disabled={!hasNext}
            onClick={() => onPageChange(page + 1)}
            className="rounded-lg bg-zinc-800 px-4 py-2 text-sm disabled:opacity-40"
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
}

interface HistoricalCodeProps {
  id: string;
  tab: HistoryTab;
}

function HistoricalCode({
  id,
  tab,
}: HistoricalCodeProps) {
  const [code, setCode] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function loadCode() {
      try {
        const sourceCode =
          tab === "submissions"
            ? (await getSubmission(id)).source_code
            : (await getHintDetail(id)).code_snapshot;

        if (!cancelled) {
          setCode(sourceCode);
        }
      } catch (err) {
        if (cancelled) return;

        setError(
          err instanceof Error
            ? err.message
            : "Failed to retrieve historical code."
        );
      }
    }

    void loadCode();

    return () => {
      cancelled = true;
    };
  }, [id, tab]);

  if (error) {
    return (
      <p className="mt-3 text-sm text-red-400">
        {error}
      </p>
    );
  }

  if (code === null) {
    return (
      <p className="mt-3 text-sm text-zinc-500">
        Loading code...
      </p>
    );
  }

  return (
    <div className="mt-4 border-t border-zinc-800 pt-3">
      <p className="mb-2 text-xs text-zinc-500">
        Historical code · Read only
      </p>

      <pre className="max-h-80 overflow-auto rounded-lg bg-black p-4 font-mono text-sm text-zinc-300">
        <code>{code}</code>
      </pre>
    </div>
  );
}