
from pathlib import Path

from services.knowledge_parser import (
    parse_document,
    split_chunks,
    load_knowledge_base,
)


def test_parser():

    document = """
# Example

## [1] arrays | Conceptual guidance

Consider repeated computations.

## [5] arrays | Detailed guidance

Review the algorithm and its correctness.
"""

    chunks = parse_document(
        text=document,
        source="test.md",
    )

    assert len(chunks) == 2

    assert chunks[0].min_hint_level == 1
    assert chunks[1].min_hint_level == 5

    assert chunks[0].topic == "arrays"

    assert chunks[0].source == "test.md"

    assert chunks[0].id != chunks[1].id

    assert chunks == parse_document(
        document,
        "test.md",
    )

    print("PASS: Structured parsing and deterministic IDs")

    changed = document.replace(
        "Consider repeated computations.",
        "Consider eliminating repeated computations.",
    )

    updated = parse_document(
        changed,
        "test.md",
    )

    assert chunks[0].id == updated[0].id

    assert (
        chunks[0].content_hash
        != updated[0].content_hash
    )

    assert chunks[1] == updated[1]

    print("PASS: Content change detection")


def test_chunking():

    large_text = "Repeated computation. " * 200

    chunks = split_chunks(
        large_text,
        max_chars=100,
    )

    assert len(chunks) > 1

    assert all(
        len(chunk) <= 100
        for chunk in chunks
    )

    print("PASS: Bounded chunk size")


def test_invalid_documents():

    invalid_documents = [
        "No valid sections.",
        "## [6] arrays | Invalid\nContent",
        "## [1] arrays | Empty",
    ]

    for document in invalid_documents:

        try:

            parse_document(
                document,
                "invalid.md",
            )

        except ValueError:
            pass

        else:

            raise AssertionError(
                "Invalid document accepted"
            )

    print("PASS: Invalid document rejection")


def test_real_knowledge_base():

    directory = (
        Path(__file__).resolve().parent
        / "knowledge_base"
    )

    chunks = load_knowledge_base(directory)

    assert len(chunks) >= 20

    assert all(
        1 <= chunk.min_hint_level <= 5
        for chunk in chunks
    )

    assert len({
        chunk.id for chunk in chunks
    }) == len(chunks)

    print(
        f"PASS: Real knowledge base "
        f"({len(chunks)} chunks)"
    )


if __name__ == "__main__":

    test_parser()
    test_chunking()
    test_invalid_documents()
    test_real_knowledge_base()

    print("\nALL KNOWLEDGE PARSER TESTS PASSED")
