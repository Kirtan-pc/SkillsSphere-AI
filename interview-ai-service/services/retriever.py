from services.qdrant_client import get_qdrant_client, get_mock_store
from services.embedder import get_embedding
from services.chunker import chunk_document
from services.reranker import rerank_results
from qdrant_client.models import Distance, VectorParams, PointStruct
from rank_bm25 import BM25Okapi
import os
import glob
import logging

logger = logging.getLogger("retriever")

COLLECTION_NAME = "skillssphere_docs"
EMBEDDING_DIM = 384  # BAAI/bge-small-en-v1.5 output dimension
TOP_K_DEFAULT = 5


def get_cosine_similarity(v1, v2):
    """Dot product of two normalized vectors equals cosine similarity."""
    return sum(x * y for x, y in zip(v1, v2))


def ingest_documents(topic: str, folder_path: str):
    """
    Reads all docs in folder, chunks them, generates embeddings, and stores them.
    Used for on-demand ingestion (not the main ingestion script).
    """
    client, is_mock = get_qdrant_client()

    pattern = os.path.join(folder_path, "*.md")
    files = glob.glob(pattern)

    all_chunks = []
    for file in files:
        file_chunks = chunk_document(file, topic)
        all_chunks.extend(file_chunks)

    if not all_chunks:
        logger.info(f"No documents found to ingest for topic: {topic} at path: {folder_path}")
        return 0

    for chunk in all_chunks:
        chunk["embedding"] = get_embedding(chunk["text"])

    if is_mock:
        store = get_mock_store()
        store[:] = [item for item in store if item["metadata"]["topic"] != topic]
        store.extend(all_chunks)
        logger.info(f"Ingested {len(all_chunks)} chunks for topic '{topic}' in local memory store.")
        return len(all_chunks)
    else:
        try:
            collections = client.get_collections().collections
            exists = any(c.name == COLLECTION_NAME for c in collections)
            if not exists:
                client.create_collection(
                    collection_name=COLLECTION_NAME,
                    vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE)
                )

            points = []
            for chunk in all_chunks:
                point_id = hash(chunk["text"]) & 0xfffffffffffffff
                points.append(PointStruct(
                    id=point_id,
                    vector=chunk["embedding"],
                    payload={
                        "text": chunk["text"],
                        "metadata": chunk["metadata"]
                    }
                ))

            client.upsert(collection_name=COLLECTION_NAME, points=points)
            logger.info(f"Ingested {len(all_chunks)} chunks for topic '{topic}' in Qdrant.")
            return len(all_chunks)
        except Exception as e:
            logger.error(f"Failed live Qdrant ingestion: {e}. Falling back to mock store.")
            store = get_mock_store()
            store[:] = [item for item in store if item["metadata"]["topic"] != topic]
            store.extend(all_chunks)
            return len(all_chunks)


def retrieve_context(query: str, topic: str, top_k: int = TOP_K_DEFAULT) -> list[str]:
    """
    Phase 6 — Retrieval Engine.

    Retrieves the top-K most relevant documentation passages for an interview question.
    Pipeline:
        Interview Question → Embedding → Qdrant/Mock Hybrid Search → Reranker → Top-K Chunks

    Returns:
        List of top-K relevant text passages (strings) for use in RAG evaluation.
        Returns relevant documentation, related concepts, definitions, and best practices.

    Raises:
        Gracefully returns empty list on any failure — evaluation fallback handles this.
    """
    if not query or not query.strip():
        logger.warning("retrieve_context called with empty query.")
        return []

    client, is_mock = get_qdrant_client()
    query_vector = get_embedding(query, is_query=True)

    # Retrieve more candidates than top_k to give the reranker good material to work with
    candidate_k = top_k * 4

    candidate_texts = []

    if is_mock:
        # --- Mock / In-Memory Hybrid Search ---
        store = get_mock_store()

        # Normalize topic for case-insensitive match
        topic_lower = topic.lower()
        filtered = [
            item for item in store
            if item.get("metadata", {}).get("topic", "").lower() == topic_lower
        ]

        if not filtered:
            logger.warning(
                f"No documents in mock store for topic '{topic}'. "
                "Have you run ingestion? Or is Qdrant Cloud configured?"
            )
            return []

        # Hybrid Search: Semantic (cosine) + Keyword (BM25)
        tokenized_corpus = [item["text"].lower().split() for item in filtered]
        bm25 = BM25Okapi(tokenized_corpus) if tokenized_corpus else None
        tokenized_query = query.lower().split()
        bm25_scores = bm25.get_scores(tokenized_query) if bm25 else [0.0] * len(filtered)

        results = []
        for i, item in enumerate(filtered):
            semantic_score = get_cosine_similarity(query_vector, item.get("embedding", []))
            # Normalize BM25 score loosely into [0, 1] range
            keyword_score = min(bm25_scores[i], 10.0) / 10.0
            # 70% semantic, 30% keyword — semantic is more reliable for technical content
            hybrid_score = (semantic_score * 0.7) + (keyword_score * 0.3)
            results.append((hybrid_score, item["text"]))

        results.sort(key=lambda x: x[0], reverse=True)
        candidate_texts = [text for _, text in results[:candidate_k]]

    else:
        # --- Live Qdrant Semantic Search ---
        try:
            logger.info(f"Querying Qdrant for topic='{topic}', query='{query[:60]}...'")
            search_result = client.search(
                collection_name=COLLECTION_NAME,
                query_vector=query_vector,
                limit=candidate_k * 2,
                with_payload=True
            )

            # Filter to the requested topic only
            topic_lower = topic.lower()
            for hit in search_result:
                payload = hit.payload or {}
                hit_topic = payload.get("metadata", {}).get("topic", "").lower()
                if hit_topic == topic_lower:
                    candidate_texts.append(payload["text"])
                    if len(candidate_texts) >= candidate_k:
                        break

            if not candidate_texts:
                logger.warning(
                    f"Qdrant returned 0 results for topic '{topic}'. "
                    "Ensure the collection is populated via ingestion."
                )

        except Exception as e:
            logger.error(f"Error searching Qdrant: {e}. Falling back to mock memory search.")
            # Graceful degradation to mock store
            store = get_mock_store()
            topic_lower = topic.lower()
            filtered = [
                item for item in store
                if item.get("metadata", {}).get("topic", "").lower() == topic_lower
            ]
            if filtered:
                tokenized_corpus = [item["text"].lower().split() for item in filtered]
                bm25 = BM25Okapi(tokenized_corpus) if tokenized_corpus else None
                tokenized_query = query.lower().split()
                bm25_scores = bm25.get_scores(tokenized_query) if bm25 else [0.0] * len(filtered)

                results = []
                for i, item in enumerate(filtered):
                    semantic_score = get_cosine_similarity(query_vector, item.get("embedding", []))
                    keyword_score = min(bm25_scores[i], 10.0) / 10.0
                    hybrid_score = (semantic_score * 0.7) + (keyword_score * 0.3)
                    results.append((hybrid_score, item["text"]))

                results.sort(key=lambda x: x[0], reverse=True)
                candidate_texts = [text for _, text in results[:candidate_k]]

    if not candidate_texts:
        logger.warning(f"No candidate texts found for query='{query}', topic='{topic}'")
        return []

    # Phase 14 Enhancement: Cross-Encoder Reranking
    # Narrows from candidate_k candidates to final top_k with higher precision
    logger.info(f"Reranking {len(candidate_texts)} candidates → top {top_k} for topic '{topic}'")
    final_results = rerank_results(query, candidate_texts, top_k=top_k)
    return final_results
