import argparse
import json

from pathlib import Path
from statistics import mean, median
from time import perf_counter

from services.retrieval_service import retrieve_knowledge


CASES = [
    {
        "name": "Binary search concept",
        "query": (
            "How can I efficiently locate a target "
            "element in a sorted array?"
        ),
        "hint_level": 1,
        "expected_topics": ["search"],
    },
    {
        "name": "Repeated pair searches",
        "query": (
            "My nested loops repeatedly scan an array "
            "to find pairs whose sum equals a target."
        ),
        "hint_level": 1,
        "expected_topics": ["arrays"],
    },
    {
        "name": "Graph exploration",
        "query": (
            "How can I explore neighboring vertices "
            "and avoid visiting the same vertex twice?"
        ),
        "hint_level": 3,
        "expected_topics": ["graphs"],
    },
    {
        "name": "Dynamic programming",
        "query": (
            "My recursive solution repeatedly solves "
            "identical smaller subproblems."
        ),
        "hint_level": 3,
        "expected_topics": ["dynamic-programming"],
    },
    {
        "name": "Compilation error",
        "query": (
            "My C++ program fails to compile because "
            "a statement is missing a semicolon."
        ),
        "hint_level": 2,
        "expected_topics": ["debugging"],
    },
    {
        "name": "Time complexity",
        "query": (
            "How do nested loops affect the number "
            "of operations as the input size grows?"
        ),
        "hint_level": 3,
        "expected_topics": ["complexity"],
    },
    {
        "name": "Stack operations",
        "query": (
            "I need to process opening and closing "
            "parentheses in reverse insertion order."
        ),
        "hint_level": 3,
        "expected_topics": ["stacks"],
    },
    {
        "name": "Unrelated query",
        "query": (
            "What ingredients are needed to prepare "
            "a traditional vegetable soup?"
        ),
        "hint_level": 3,
        "expected_topics": None,
    },
]


def evaluate_case(case, top_k, min_similarity):

    started = perf_counter()

    try:

        chunks = retrieve_knowledge(
            query=case["query"],
            hint_level=case["hint_level"],
            top_k=top_k,
            min_similarity=min_similarity,
        )

    except Exception as error:

        return {
            "case": case["name"],
            "status": "error",
            "error_type": type(error).__name__,
        }

    latency_ms = round(
        (perf_counter() - started) * 1000
    )

    sources = [
        chunk.source.model_dump()
        for chunk in chunks
    ]

    eligible = all(
        source["min_hint_level"] <= case["hint_level"]
        for source in sources
    )

    expected_topics = case["expected_topics"]

    relevant_rank = None
    hit = None
    reciprocal_rank = None
    no_match_correct = None

    if expected_topics is not None:

        for rank, source in enumerate(
            sources,
            start=1,
        ):

            if source["topic"] in expected_topics:
                relevant_rank = rank
                break

        hit = relevant_rank is not None

        reciprocal_rank = (
            1 / relevant_rank
            if relevant_rank is not None
            else 0.0
        )

    else:

        no_match_correct = len(sources) == 0

    return {
        "case": case["name"],
        "status": "success",
        "hint_level": case["hint_level"],
        "expected_topics": expected_topics,
        "latency_ms": latency_ms,
        "hint_level_eligible": eligible,
        "hit": hit,
        "relevant_rank": relevant_rank,
        "reciprocal_rank": reciprocal_rank,
        "no_match_correct": no_match_correct,
        "sources": sources,
    }


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--top-k",
        type=int,
        default=3,
    )

    parser.add_argument(
        "--min-similarity",
        type=float,
        default=0.65,
    )

    parser.add_argument(
        "--output",
        default="retrieval_eval_results.json",
    )

    args = parser.parse_args()

    if args.top_k < 1:
        parser.error("--top-k must be positive")

    if not 0 <= args.min_similarity <= 1:
        parser.error(
            "--min-similarity must be between 0 and 1"
        )

    results = []

    print("========== RETRIEVAL EVALUATION ==========")

    for index, case in enumerate(CASES, start=1):

        print(
            f"\n[{index}/{len(CASES)}] "
            f"{case['name']}"
        )

        result = evaluate_case(
            case,
            args.top_k,
            args.min_similarity,
        )

        results.append(result)

        print(json.dumps(result, indent=2))

    successful = [
        result for result in results
        if result["status"] == "success"
    ]

    relevant_cases = [
        result for result in successful
        if result["expected_topics"] is not None
    ]

    negative_cases = [
        result for result in successful
        if result["expected_topics"] is None
    ]

    failed_relevant_cases = sum(
        case["expected_topics"] is not None
        and result["status"] != "success"
        for case, result in zip(CASES, results)
    )

    latencies = [
        result["latency_ms"]
        for result in successful
    ]

    summary = {
        "total_cases": len(CASES),

        "successful_requests": len(successful),

        "success_rate_percent": round(
            100 * len(successful) / len(CASES),
            2,
        ),

        "top_k": args.top_k,

        "min_similarity": args.min_similarity,

        "relevant_cases": len(relevant_cases),

        "failed_relevant_cases": failed_relevant_cases,

        "hit_at_k_percent": round(
            100 * mean(
                result["hit"]
                for result in relevant_cases
            ),
            2,
        ) if relevant_cases else None,

        "mean_reciprocal_rank": round(
            mean(
                result["reciprocal_rank"]
                for result in relevant_cases
            ),
            4,
        ) if relevant_cases else None,

        "hint_level_eligibility_percent": round(
            100 * mean(
                result["hint_level_eligible"]
                for result in successful
            ),
            2,
        ) if successful else None,

        "unrelated_query_rejection_percent": round(
            100 * mean(
                result["no_match_correct"]
                for result in negative_cases
            ),
            2,
        ) if negative_cases else None,

        "mean_latency_ms": round(
            mean(latencies),
            2,
        ) if latencies else None,

        "median_latency_ms": median(
            latencies
        ) if latencies else None,
    }

    print("\n========== EVALUATION SUMMARY ==========")

    print(json.dumps(summary, indent=2))

    Path(args.output).write_text(
        json.dumps(
            {
                "summary": summary,
                "results": results,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    print(f"\nResults saved to: {args.output}")


if __name__ == "__main__":
    main()