import type { Problem } from "@/lib/problems";

interface ProblemPanelProps {
    problem: Problem;
}

export default function ProblemPanel({
    problem,
}: ProblemPanelProps) {

    const level = problem.difficulty.toLowerCase();
    const badge = level === "easy"
        ? "bg-emerald-400/10 text-emerald-300"
        : level === "medium"
        ? "bg-amber-400/10 text-amber-300"
        : level === "hard"
        ? "bg-rose-400/10 text-rose-300"
        : "bg-zinc-800 text-zinc-300";

    return (
        <section
            aria-label="Problem statement"
            tabIndex={0}
            className="as-problem h-full min-h-0 overflow-y-auto rounded-xl border border-zinc-800 bg-zinc-900 p-4 sm:p-5"
        >
            <div className="flex flex-wrap items-center gap-3">
                <h2 className="text-xl font-semibold tracking-tight">
                    {problem.id}. {problem.title}
                </h2>
                <span className={`rounded-full px-2.5 py-1 text-xs font-medium capitalize ${badge}`}>
                    {problem.difficulty}
                </span>
            </div>

            <p className="mt-4 whitespace-pre-line leading-relaxed text-zinc-300">
                {problem.statement}
            </p>

            <div className="mt-4">

                <h3 className="mb-2 font-semibold text-white">
                    Input Format
                </h3>

                <p className="text-sm leading-6 text-zinc-300">
                    {problem.input_format}
                </p>

            </div>


            <div className="mt-4">

                <h3 className="mb-2 font-semibold text-white">
                    Output Format
                </h3>

                <p className="text-sm leading-6 text-zinc-300">
                    {problem.output_format}
                </p>

            </div>

            {problem.examples.map((example, index) => (
                <div key={index}>

                    <h3 className="mt-5 font-semibold">
                        Example {index + 1}
                    </h3>

                    <pre className="mt-2 overflow-x-auto rounded-lg border border-zinc-800 bg-zinc-950 p-3 text-sm">
                        {example}
                    </pre>

                </div>
            ))}

            <h3 className="mt-5 font-semibold">
                Constraints
            </h3>

            <ul className="mt-2 list-disc pl-6 text-sm leading-6 text-zinc-300">

                {problem.constraints.map((constraint, index) => (
                    <li key={index}>
                        {constraint}
                    </li>
                ))}

            </ul>

        </section>
    );
}