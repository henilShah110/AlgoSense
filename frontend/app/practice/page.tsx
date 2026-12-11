"use client";

import Link from "next/link";
import { useState } from "react";

import ProblemPanel from "@/components/ProblemPanel";
import CodeEditor from "@/components/CodeEditor";
import AICoach from "@/components/AICoach";
import ExecutionPanel from "@/components/ExecutionPanel";
import type { ExecutionSnapshot } from "@/lib/api";
import { TWO_SUM } from "@/lib/problems";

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

    const problem = TWO_SUM;
        
    const matchingExecutionContext =
        executionSnapshot !== null &&
        executionSnapshot.problemId === problem.id &&
        executionSnapshot.code === code
            ? executionSnapshot.context
            : null;


    const hasStaleExecutionContext =
        executionSnapshot !== null &&
        matchingExecutionContext === null;

    return (
        <main className="min-h-screen bg-zinc-950 text-white">

            <header className="flex items-center justify-between border-b border-zinc-800 px-6 py-4">

                <Link
                    href="/"
                    className="text-2xl font-bold text-blue-400"
                >
                    AlgoSense
                </Link>

                <span className="text-sm text-zinc-400">
                    Practice Workspace
                </span>

            </header>

            <div className="grid grid-cols-1 gap-4 p-4 lg:grid-cols-2">

                <div className="h-[75vh] min-h-0 overflow-y-auto">
                    <ProblemPanel
                        problem={problem}
                    />
                </div>

                <div className="h-[75vh] min-h-0 overflow-hidden">
                    <CodeEditor
                        code={code}
                        onCodeChange={setCode}
                    />
                </div>

                <div className="lg:col-span-2">
                    <ExecutionPanel
                        code={code}
                        problemId={problem.id}
                        onExecutionComplete={setExecutionSnapshot}
                    />
                </div>

                <div className="lg:col-span-2">

                    <AICoach
                        problem={problem}
                        code={code}
                        executionContext={matchingExecutionContext}
                        hasStaleExecutionContext={hasStaleExecutionContext}
                    />

                </div>

            </div>

        </main>
    );
}

