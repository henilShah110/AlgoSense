import type { CoachingResponse, MistakeType } from "@/lib/persistenceTypes";
import RetrievalSources from "@/components/RetrievalSources";

import type {
    RetrievalMetadata,
} from "@/lib/persistenceTypes";

const labels: Record<MistakeType, string> = {
    none: "No specific issue identified",
    conceptual: "Conceptual issue",
    algorithmic: "Algorithmic issue",
    logical: "Logical issue",
    implementation: "Implementation issue",
    syntax: "Syntax / compilation issue",
    runtime: "Runtime issue",
    complexity: "Performance / complexity issue",
    edge_case: "Potential edge case",
    unknown: "Issue not established",
};

interface CoachingCardProps {
    hint: string;
    coaching?: CoachingResponse | null;
    fallback?: boolean | null;
    retrieval?: RetrievalMetadata | null;
}

export default function CoachingCard({ hint, coaching, fallback, retrieval }: CoachingCardProps) {
    return (
        <div className="space-y-3 break-words text-sm leading-relaxed text-zinc-300">
            {fallback && (
                <p className="rounded-lg border border-amber-800/60 bg-amber-950/30 p-3 text-amber-300">
                    The coach returned a conservative fallback. This hint does not unlock another assistance level.
                </p>
            )}
            {coaching && (
                <div className="rounded-lg border border-zinc-800 bg-zinc-900 p-3">
                    <p className="mb-2 font-medium text-blue-300">
                        {labels[coaching.mistake_type] ?? "Issue not established"}
                    </p>
                    <h3 className="mb-1 text-xs font-medium text-zinc-400">AI diagnosis</h3>
                    <p className="whitespace-pre-wrap">{coaching.diagnosis}</p>
                </div>
            )}
            <div className="rounded-lg border border-blue-900/70 bg-blue-950/20 p-3">
                <h3 className="mb-1 font-semibold text-blue-300">Your hint</h3>
                <p className="whitespace-pre-wrap">{hint}</p>
            </div>
            {coaching && (
                <>
                    <div className="rounded-lg border border-zinc-800 bg-zinc-900 p-3">
                        <h3 className="mb-2 text-xs font-medium text-zinc-400">
                            Estimated current complexity
                        </h3>
                        <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                            {[
                                ["Time", coaching.estimated_time_complexity],
                                ["Auxiliary space", coaching.estimated_space_complexity],
                            ].map(([label, value]) => (
                                <div key={label} className="rounded-md bg-zinc-950 p-3">
                                    <p className="text-xs text-zinc-400">{label}</p>
                                    <p className="mt-1 font-mono text-zinc-200">{value ?? "Not established"}</p>
                                </div>
                            ))}
                        </div>
                    </div>
                    <div className="rounded-lg border border-zinc-800 bg-zinc-900 p-3">
                        <h3 className="mb-1 font-medium text-emerald-300">Think about this</h3>
                        <p className="whitespace-pre-wrap">{coaching.guiding_question}</p>
                    </div>
                </>
            )}
            <RetrievalSources
                retrieval={retrieval}
                fallback={fallback}
            />
        </div>
    );
}
