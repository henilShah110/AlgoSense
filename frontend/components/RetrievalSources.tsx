import type {
    RetrievalMetadata,
} from "@/lib/persistenceTypes";


interface RetrievalSourcesProps {
    retrieval?: RetrievalMetadata | null;
    fallback?: boolean | null;
}


export default function RetrievalSources({
    retrieval,
    fallback,
}: RetrievalSourcesProps) {

    // Historical and legacy hints may not have retrieval data.
    if (!retrieval) {
        return null;
    }

    if (fallback) {
        return (
            <div className="rounded-lg border border-zinc-800
                bg-zinc-900/50 p-3 text-xs text-zinc-500">
                Retrieved references are not attributed to
                this safety fallback.
            </div>
        );
    }

    if (retrieval.status === "unavailable") {
        return (
            <div className="rounded-lg border border-zinc-800
                bg-zinc-900/50 p-3 text-xs text-zinc-500">
                Knowledge retrieval was unavailable.
                Standard AI coaching was provided.
            </div>
        );
    }

    if (
        retrieval.status === "no_match" ||
        retrieval.sources.length === 0
    ) {
        return (
            <div className="rounded-lg border border-zinc-800
                bg-zinc-900/50 p-3 text-xs text-zinc-500">
                No sufficiently relevant knowledge
                references were retrieved.
            </div>
        );
    }

    return (
        <details className="rounded-lg border border-zinc-800
            bg-zinc-900/50 p-3">

            <summary className="cursor-pointer text-xs
                font-medium text-zinc-300">

                Knowledge references ({retrieval.sources.length})

            </summary>

            <div className="mt-3 space-y-2">

                {retrieval.sources.map((source) => (

                    <div
                        key={source.chunk_id}
                        className="rounded-md border border-zinc-800
                            bg-zinc-950/50 p-3"
                    >

                        <div className="flex flex-wrap items-center
                            justify-between gap-2">

                            <span className="text-xs font-medium
                                text-zinc-200">

                                {source.title}

                            </span>

                            <span className="text-xs tabular-nums
                                text-emerald-400">

                                {source.similarity.toFixed(3)}

                            </span>

                        </div>

                        <div className="mt-2 flex flex-wrap gap-2
                            text-xs text-zinc-500">

                            <span>
                                {source.topic}
                            </span>

                            <span>
                                ·
                            </span>

                            <span>
                                Level {source.min_hint_level}+
                            </span>

                            <span>
                                ·
                            </span>

                            <span>
                                {source.source}
                            </span>

                        </div>

                    </div>

                ))}

                <p className="text-xs text-zinc-500">
                    Retrieval completed in {retrieval.latency_ms} ms.
                    Scores represent semantic similarity.
                </p>

                <p className="text-xs text-zinc-500">
                    These references were supplied as context
                    to the AI coach.
                </p>

            </div>

        </details>
    );
}