
import hashlib
import json
import re
import textwrap

from dataclasses import dataclass
from pathlib import Path


MAX_CHUNK_CHARACTERS = 900

SECTION_PATTERN = re.compile(
    r"^## \[([1-5])\] ([a-z0-9_-]+) \| (.+)$"
)


@dataclass(frozen=True)
class ParsedChunk:

    id: str
    source: str
    topic: str
    title: str
    content: str
    min_hint_level: int
    content_hash: str


def hash_text(value: str) -> str:

    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


def split_chunks(
    content: str,
    max_chars: int = MAX_CHUNK_CHARACTERS,
) -> list[str]:

    if max_chars <= 0:
        raise ValueError("Chunk size must be positive")

    paragraphs = [
        paragraph.strip()
        for paragraph in re.split(
            r"\n\s*\n",
            content,
        )
        if paragraph.strip()
    ]

    chunks = []
    current = ""

    for paragraph in paragraphs:

        pieces = textwrap.wrap(
            paragraph,
            width=max_chars,
        )

        for piece in pieces:

            candidate = (
                f"{current}\n\n{piece}"
                if current else piece
            )

            if len(candidate) <= max_chars:
                current = candidate

            else:
                if current:
                    chunks.append(current)

                current = piece

    if current:
        chunks.append(current)

    return chunks


def parse_document(
    text: str,
    source: str,
) -> list[ParsedChunk]:

    sections = []

    current_header = None
    current_lines = []

    for line in text.splitlines():

        match = SECTION_PATTERN.fullmatch(
            line.strip()
        )

        if match:

            if current_header is not None:

                sections.append(
                    (
                        current_header,
                        "\n".join(current_lines),
                    )
                )

            level, topic, title = match.groups()

            current_header = (
                int(level),
                topic,
                title.strip(),
            )

            current_lines = []

        elif line.strip().startswith("## "):

            raise ValueError(
                f"Invalid section heading in {source}: "
                f"{line}"
            )

        elif current_header is not None:

            current_lines.append(line)

    if current_header is not None:

        sections.append(
            (
                current_header,
                "\n".join(current_lines),
            )
        )

    if not sections:
        raise ValueError(
            f"No valid knowledge sections in {source}"
        )

    chunks = []

    seen_headers = set()

    for header, content in sections:

        level, topic, title = header

        if header in seen_headers:
            raise ValueError(
                f"Duplicate knowledge section: {title}"
            )

        seen_headers.add(header)

        if (
            len(source) > 255
            or len(topic) > 80
            or not title
            or len(title) > 200
        ):
            raise ValueError(
                "Invalid knowledge metadata length"
            )

        parts = split_chunks(content)

        if not parts:
            raise ValueError(
                f"Empty knowledge section: {title}"
            )

        for index, part in enumerate(parts):

            identity = json.dumps([
                source,
                topic,
                title,
                level,
                index,
            ])

            content_hash = hash_text(
                json.dumps([
                    topic,
                    title,
                    level,
                    part,
                ])
            )

            chunks.append(
                ParsedChunk(
                    id=hash_text(identity),
                    source=source,
                    topic=topic,
                    title=title,
                    content=part,
                    min_hint_level=level,
                    content_hash=content_hash,
                )
            )

    return chunks


def load_knowledge_base(
    directory: Path,
) -> list[ParsedChunk]:

    documents = sorted(
        directory.rglob("*.md")
    )

    if not documents:
        raise ValueError(
            f"No Markdown documents found in {directory}"
        )

    chunks = []

    for document in documents:

        source = document.relative_to(
            directory
        ).as_posix()

        text = document.read_text(
            encoding="utf-8"
        )

        chunks.extend(
            parse_document(
                text=text,
                source=source,
            )
        )

    return chunks
