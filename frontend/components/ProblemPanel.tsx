import type { Problem } from "@/lib/problems";

interface ProblemPanelProps {
    problem: Problem;
}

export default function ProblemPanel({
    problem,
}: ProblemPanelProps) {

    return (
        <div className="h-full min-h-0 overflow-y-auto rounded-lg border border-zinc-800 bg-zinc-900 p-6">

            <h2 className="text-2xl font-bold">
                {problem.id}. {problem.title}
            </h2>

            <span className="mt-2 inline-block text-sm font-semibold text-green-400">
                {problem.difficulty}
            </span>

            <p className="mt-6 leading-relaxed text-zinc-300">
                {problem.statement}
            </p>

            <div className="mt-4">

                <h3 className="mb-2 font-semibold text-white">
                    Input Format
                </h3>

                <p className="text-sm text-zinc-300">
                    {problem.input_format}
                </p>

            </div>


            <div className="mt-4">

                <h3 className="mb-2 font-semibold text-white">
                    Output Format
                </h3>

                <p className="text-sm text-zinc-300">
                    {problem.output_format}
                </p>

            </div>

            {problem.examples.map((example, index) => (
                <div key={index}>

                    <h3 className="mt-6 font-semibold">
                        Example {index + 1}
                    </h3>

                    <pre className="mt-2 overflow-x-auto rounded-md bg-zinc-950 p-4 text-sm">
                        {example}
                    </pre>

                </div>
            ))}

            <h3 className="mt-6 font-semibold">
                Constraints
            </h3>

            <ul className="mt-2 list-disc pl-6 text-sm text-zinc-300">

                {problem.constraints.map((constraint, index) => (
                    <li key={index}>
                        {constraint}
                    </li>
                ))}

            </ul>

        </div>
    );
}