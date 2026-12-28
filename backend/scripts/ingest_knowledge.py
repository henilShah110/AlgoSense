
from dataclasses import asdict
from pathlib import Path

from sqlalchemy import select, delete

from database import SessionLocal
from models.knowledge_chunk import KnowledgeChunk

from services.embeddings import (
    EMBEDDING_MODEL,
    embed_documents,
)

from services.knowledge_parser import (
    load_knowledge_base,
)


KNOWLEDGE_DIRECTORY = (
    Path(__file__).resolve().parents[1]
    / "knowledge_base"
)

BATCH_SIZE = 8


def ingest_knowledge():

    chunks = load_knowledge_base(
        KNOWLEDGE_DIRECTORY
    )

    sources = sorted({
        chunk.source
        for chunk in chunks
    })

    print(f"Documents: {len(sources)}")
    print(f"Total chunks: {len(chunks)}")

    with SessionLocal() as db:

        rows = db.execute(
            select(
                KnowledgeChunk.id,
                KnowledgeChunk.content_hash,
                KnowledgeChunk.embedding_model,
            )
            .where(
                KnowledgeChunk.source.in_(sources)
            )
        ).all()

    existing = {
        row.id: (
            row.content_hash,
            row.embedding_model,
        )
        for row in rows
    }

    pending = [
        chunk
        for chunk in chunks
        if existing.get(chunk.id) != (
            chunk.content_hash,
            EMBEDDING_MODEL,
        )
    ]

    print(f"Unchanged chunks: {len(chunks) - len(pending)}")
    print(f"Chunks to embed: {len(pending)}")

    vectors = {}

    # No database transaction is held open
    # during external embedding API requests.

    for offset in range(
        0,
        len(pending),
        BATCH_SIZE,
    ):

        batch = pending[
            offset:offset + BATCH_SIZE
        ]

        print(
            f"Embedding batch "
            f"{offset // BATCH_SIZE + 1}...",
            flush=True,
        )

        batch_vectors = embed_documents([
            f"{chunk.title}\n\n{chunk.content}"
            for chunk in batch
        ])

        for chunk, vector in zip(
            batch,
            batch_vectors,
        ):

            vectors[chunk.id] = vector

    current_ids = [
        chunk.id
        for chunk in chunks
    ]

    # Persist only after all embeddings succeed.

    with SessionLocal.begin() as db:

        for chunk in pending:

            row = KnowledgeChunk(
                **asdict(chunk),
                embedding_model=EMBEDDING_MODEL,
                embedding=vectors[chunk.id],
            )

            db.merge(row)

        # Remove outdated sections only from the
        # source documents included in this ingestion.

        deleted = db.execute(
            delete(KnowledgeChunk)
            .where(
                KnowledgeChunk.source.in_(sources),
                KnowledgeChunk.id.not_in(current_ids),
            )
        )

        removed_count = deleted.rowcount

    print(f"Inserted or updated: {len(pending)}")
    print(f"Obsolete chunks removed: {removed_count}")
    print("\nKNOWLEDGE INGESTION COMPLETE")


if __name__ == "__main__":

    ingest_knowledge()
