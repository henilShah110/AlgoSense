#This script will run both configurations against identical problems, 
# alternate execution order to reduce ordering bias, and save incremental results.

import argparse
import json

from collections import Counter
from pathlib import Path
from statistics import mean, median

from evaluate_coaching import (
    CASES,
    evaluate_case,
    summarize,
)

from services import llm


def compare_results(pairs):

    baseline = [
        pair["baseline"]
        for pair in pairs
    ]

    rag = [
        pair["rag"]
        for pair in pairs
    ]

    successful_pairs = [
        pair for pair in pairs
        if pair["baseline"]["status"] == "success"
        and pair["rag"]["status"] == "success"
    ]

    latency_differences = [
        pair["rag"]["latency_ms"]
        - pair["baseline"]["latency_ms"]
        for pair in successful_pairs
    ]

    retrieval_results = [
        result["retrieval"]
        for result in rag
        if result.get("retrieval") is not None
    ]

    retrieval_latencies = [
        result["latency_ms"]
        for result in retrieval_results
    ]

    retrieval_statuses = Counter(
        result["status"]
        for result in retrieval_results
    )

    source_counts = [
        len(result["sources"])
        for result in retrieval_results
    ]

    improved = 0
    regressed = 0
    unchanged = 0

    for pair in successful_pairs:

        baseline_correct = pair["baseline"].get(
            "classification_correct"
        )

        rag_correct = pair["rag"].get(
            "classification_correct"
        )

        if (
            baseline_correct is None
            or rag_correct is None
        ):
            continue

        if not baseline_correct and rag_correct:
            improved += 1

        elif baseline_correct and not rag_correct:
            regressed += 1

        else:
            unchanged += 1

    level_violations = []

    for result in rag:

        retrieval = result.get("retrieval")

        if retrieval is None:
            continue

        for source in retrieval["sources"]:

            if (
                source["min_hint_level"]
                > result["hint_level"]
            ):

                level_violations.append({
                    "case": result["case"],
                    "title": source["title"],
                    "hint_level": result["hint_level"],
                    "minimum_level": source[
                        "min_hint_level"
                    ],
                })

    return {

        "model": llm.MODEL,

        "total_pairs": len(pairs),

        "successful_pairs": len(successful_pairs),

        "baseline": summarize(baseline),

        "rag": summarize(rag),

        "comparison": {

            "classification_improved": improved,

            "classification_regressed": regressed,

            "classification_unchanged": unchanged,

            "mean_added_latency_ms": (
                round(mean(latency_differences), 2)
                if latency_differences
                else None
            ),

            "median_added_latency_ms": (
                round(median(latency_differences), 2)
                if latency_differences
                else None
            ),

            "mean_retrieval_latency_ms": (
                round(mean(retrieval_latencies), 2)
                if retrieval_latencies
                else None
            ),

            "mean_retrieved_sources": (
                round(mean(source_counts), 2)
                if source_counts
                else None
            ),

            "retrieval_statuses": dict(
                retrieval_statuses
            ),

            "hint_level_violations": level_violations,

            "hint_level_violation_count": len(
                level_violations
            ),
        },
    }


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--limit",
        type=int,
        default=len(CASES),
        choices=range(1, len(CASES) + 1),
    )

    parser.add_argument(
        "--output",
        default="rag_comparison.json",
    )

    args = parser.parse_args()

    selected = CASES[:args.limit]

    pairs = []

    print("========== RAG COMPARISON ==========")
    print(f"Model: {llm.MODEL}")
    print(f"Cases: {len(selected)}")
    print(f"Generation requests: {len(selected) * 2}")

    for index, case in enumerate(
        selected,
        start=1,
    ):

        print(
            f"\n[{index}/{len(selected)}] "
            f"{case['name']}",
            flush=True,
        )

        pair = {
            "case": case["name"],
        }

        # Alternate order to reduce ordering bias.

        configurations = (
            [("baseline", False), ("rag", True)]
            if index % 2 == 1
            else [("rag", True), ("baseline", False)]
        )

        for name, enabled in configurations:

            print(
                f"Running {name}...",
                flush=True,
            )

            result = evaluate_case(
                case,
                use_retrieval=enabled,
            )

            pair[name] = result

            print(
                f"  Status: {result['status']}"
            )

            print(
                f"  Latency: {result.get('latency_ms')} ms"
            )

            if result["status"] == "success":

                print(
                    f"  Category: "
                    f"{result['predicted_category']}"
                )

                print(
                    f"  Fallback: "
                    f"{result['guardrail_fallback']}"
                )

                retrieval = result.get("retrieval")

                if retrieval is not None:

                    print(
                        f"  Retrieval: "
                        f"{retrieval['status']}"
                    )

                    print(
                        f"  Sources: "
                        f"{len(retrieval['sources'])}"
                    )

            else:

                print(
                    f"  Error: {result.get('error_type')}"
                )

        pairs.append(pair)

        # Save raw results even if interrupted later.

        Path(args.output).write_text(
            json.dumps(
                {"pairs": pairs},
                indent=2,
            ),
            encoding="utf-8",
        )

    summary = compare_results(pairs)

    report = {
        "summary": summary,
        "pairs": pairs,
    }

    Path(args.output).write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\n========== COMPARISON SUMMARY ==========")

    print(json.dumps(summary, indent=2))

    print(f"\nResults saved to: {args.output}")


if __name__ == "__main__":
    main()