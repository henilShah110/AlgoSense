"use client";

import { useState } from "react";
import type { EvaluationResult } from "@/lib/api";


interface SubmissionResultProps {
    result: EvaluationResult;
}


export default function SubmissionResult({
    result,
}: SubmissionResultProps) {

    const [selectedIndex, setSelectedIndex] = useState(
        Math.max(0, result.results.length - 1)
    );

    const selectedTest = result.results[selectedIndex];

    const accepted = result.status_id === 3;

    const progress =
        result.total_tests > 0
            ? (result.passed_tests / result.total_tests) * 100
            : 0;


    return (

        <section className="mt-5 space-y-5 rounded-xl
                            border border-zinc-800 bg-zinc-950 p-5">

            {/* Final Verdict */}

            <div>

                <p className="mb-2 text-sm text-zinc-400">
                    Submission Result
                </p>

                <h2
                    className={`text-2xl font-bold ${
                        accepted
                            ? "text-green-400"
                            : "text-red-400"
                    }`}
                >
                    {result.verdict}
                </h2>

                <p className="mt-1 text-sm text-zinc-400">
                    {result.passed_tests} of {result.total_tests}
                    {" "}test cases passed
                </p>

            </div>


            {/* Progress Bar */}

            <div className="h-2 overflow-hidden rounded-full
                            bg-zinc-800">

                <div
                    className="h-full rounded-full bg-green-500
                               transition-all"
                    style={{ width: `${progress}%` }}
                />

            </div>


            {/* Submission Statistics */}

            <div className="grid grid-cols-2 gap-3 md:grid-cols-4">

                <div className="rounded-lg bg-zinc-900 p-3">

                    <p className="text-xs text-zinc-400">
                        Passed
                    </p>

                    <p className="mt-1 text-xl font-semibold
                                  text-green-400">
                        {result.passed_tests}/{result.total_tests}
                    </p>

                </div>


                <div className="rounded-lg bg-zinc-900 p-3">

                    <p className="text-xs text-zinc-400">
                        Executed
                    </p>

                    <p className="mt-1 text-xl font-semibold">
                        {result.executed_tests}/{result.total_tests}
                    </p>

                </div>


                <div className="rounded-lg bg-zinc-900 p-3">

                    <p className="text-xs text-zinc-400">
                        Total Runtime
                    </p>

                    <p className="mt-1 text-xl font-semibold">
                        {result.results.some(t => t.time !== null)
                            ? `${(result.total_runtime * 1000).toFixed(2)} ms`
                            : "N/A"}
                    </p>

                </div>


                <div className="rounded-lg bg-zinc-900 p-3">

                    <p className="text-xs text-zinc-400">
                        Peak Memory
                    </p>

                    <p className="mt-1 text-xl font-semibold">
                        {result.results.some(t => t.memory !== null)
                            ? `${result.max_memory} KB`
                            : "N/A"}
                    </p>

                </div>

            </div>


            {/* Test Case Navigation */}

            <div>

                <h3 className="mb-3 text-sm font-medium
                               text-zinc-300">
                    Test Cases
                </h3>

                <div className="flex flex-wrap gap-2">

                    {Array.from(
                        { length: result.total_tests },
                        (_, index) => {

                            const test = result.results[index];

                            const executed = test !== undefined;

                            const passed = test?.passed;

                            const selected =
                                selectedIndex === index;

                            return (

                                <button
                                    key={index}
                                    disabled={!executed}
                                    onClick={() =>
                                        setSelectedIndex(index)
                                    }
                                    className={`
                                        min-w-20 rounded-lg border
                                        px-3 py-2 text-sm transition
                                        ${
                                            !executed
                                                ? "cursor-not-allowed border-zinc-800 bg-zinc-900 text-zinc-600"
                                                : passed
                                                    ? "border-green-800 bg-green-950 text-green-400"
                                                    : "border-red-800 bg-red-950 text-red-400"
                                        }
                                        ${
                                            selected && executed
                                                ? "ring-2 ring-blue-500"
                                                : ""
                                        }
                                    `}
                                >

                                    <div>
                                        Test {test?.test_case_id ?? index + 1}
                                    </div>

                                    <div className="mt-1 text-xs">
                                        {!executed
                                            ? "Skipped"
                                            : passed
                                                ? "Passed"
                                                : "Failed"}
                                    </div>

                                </button>
                            );
                        }
                    )}

                </div>

            </div>


            {/* Selected Test Details */}

            {selectedTest && (

                <div className="space-y-4 rounded-lg
                                border border-zinc-800
                                bg-zinc-900 p-4">

                    <div className="flex flex-wrap items-center
                                    justify-between gap-2">

                        <h3 className="font-semibold">

                            Test Case {selectedTest.test_case_id}

                            <span className="ml-2 text-xs
                                             font-normal text-zinc-500">

                                {selectedTest.is_hidden
                                    ? "Hidden"
                                    : "Public"}

                            </span>

                        </h3>

                        <span
                            className={
                                selectedTest.passed
                                    ? "text-green-400"
                                    : "text-red-400"
                            }
                        >
                            {selectedTest.status}
                        </span>

                    </div>


                    {/* Hidden Test Protection */}

                    {selectedTest.is_hidden ? (

                        <div className="rounded-lg border
                                        border-zinc-700 bg-zinc-950
                                        p-3 text-sm text-zinc-400">

                            This test case is hidden. Input and
                            output details are not available.

                        </div>

                    ) : (

                        <div className="space-y-3">

                            <div>

                                <p className="mb-1 text-xs
                                              text-zinc-400">
                                    Input
                                </p>

                                <pre className="overflow-auto
                                                whitespace-pre-wrap
                                                rounded-lg bg-zinc-950
                                                p-3 font-mono text-sm">
                                    {selectedTest.stdin ?? "(Unavailable)"}
                                </pre>

                            </div>


                            <div>

                                <p className="mb-1 text-xs
                                              text-zinc-400">
                                    Expected Output
                                </p>

                                <pre className="overflow-auto
                                                whitespace-pre-wrap
                                                rounded-lg bg-zinc-950
                                                p-3 font-mono text-sm
                                                text-green-400">
                                    {selectedTest.expected_output
                                        ?? "(Unavailable)"}
                                </pre>

                            </div>


                            <div>

                                <p className="mb-1 text-xs
                                              text-zinc-400">
                                    Your Output
                                </p>

                                <pre
                                    className={`overflow-auto
                                                whitespace-pre-wrap
                                                rounded-lg bg-zinc-950
                                                p-3 font-mono text-sm
                                                ${
                                                    selectedTest.passed
                                                        ? "text-green-400"
                                                        : "text-red-400"
                                                }`}
                                >
                                    {selectedTest.actual_output
                                        || "(No output)"}
                                </pre>

                            </div>


                            {/* Execution Diagnostics */}

                            {[
                                {
                                    label: "Compilation Output",
                                    value: selectedTest.compile_output,
                                },
                                {
                                    label: "Standard Error",
                                    value: selectedTest.stderr,
                                },
                                {
                                    label: "Execution Message",
                                    value: selectedTest.message,
                                },
                            ].map(({ label, value }) => (

                                value && (

                                    <div key={label}>

                                        <p className="mb-1 text-xs
                                                      text-red-400">
                                            {label}
                                        </p>

                                        <pre className="max-h-60
                                                        overflow-auto
                                                        whitespace-pre-wrap
                                                        rounded-lg
                                                        bg-zinc-950 p-3
                                                        font-mono text-sm
                                                        text-red-300">
                                            {value}
                                        </pre>

                                    </div>
                                )
                            ))}

                        </div>
                    )}


                    {/* Individual Test Statistics */}

                    <div className="flex flex-wrap gap-4
                                    text-xs text-zinc-400">

                        <span>
                            Runtime:{" "}
                            {selectedTest.time !== null
                                ? `${(selectedTest.time * 1000).toFixed(2)} ms`
                                : "N/A"}
                        </span>

                        <span>
                            Memory:{" "}
                            {selectedTest.memory !== null
                                ? `${selectedTest.memory} KB`
                                : "N/A"}
                        </span>

                    </div>

                </div>
            )}

        </section>
    );
}