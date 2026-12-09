"use client";

import { useState } from "react";
import { getHint } from "@/lib/api";
import type { Problem } from "@/lib/problems";

interface AICoachProps {
    problem: Problem;
    code: string;
}

export default function AICoach({
    problem,
    code,
}: AICoachProps) {

    const [question, setQuestion] = useState("");

    const [hint, setHint] = useState(
        "Hello! I'm your AI coding coach. Ask me for a hint whenever you're stuck."
    );

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    async function handleSubmit() {

        if (!question.trim() || loading) {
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

            const response = await getHint({
                problem_statement: problemContext,
                code: code,
                question: question,
            });

            setHint(response.hint);
            setQuestion("");

        } catch (err) {

            setError(
                err instanceof Error
                    ? err.message
                    : "Something went wrong."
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
                    disabled={loading}
                    className="min-w-0 flex-1 rounded-lg border border-zinc-700 bg-zinc-950 px-4 py-3 outline-none focus:border-blue-500 disabled:opacity-50"
                />

                <button
                    type="submit"
                    disabled={loading || !question.trim()}
                    className="rounded-lg bg-blue-600 px-5 py-3 font-semibold hover:bg-blue-700 disabled:opacity-50"
                >
                    {loading ? "Thinking..." : "Get Hint"}
                </button>

            </form>

        </div>
    );
}