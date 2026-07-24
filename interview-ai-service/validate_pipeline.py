"""
Quick validation script for Phase 3, 4, 5 pipeline.
Run from interview-ai-service/ directory:
    python validate_pipeline.py

Checks:
  1. chunker reads all docs and produces chunks
  2. Every chunk has full metadata (topic, subtopic, difficulty, source, section)
  3. Chunk word count is within 450 +/- overlap (not too big, not empty)
  4. Embedder produces a 384-dim vector for a sample chunk
"""
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.chunker import chunk_document, DEFAULT_CHUNK_SIZE_WORDS, DEFAULT_OVERLAP_WORDS

KNOWLEDGE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "knowledge")

REQUIRED_METADATA_FIELDS = {"topic", "subtopic", "difficulty", "source", "section"}

def validate_chunking():
    print("=" * 60)
    print("PHASE 3 & 4 VALIDATION: Chunking Pipeline")
    print("=" * 60)
    print(f"Config: chunk_size={DEFAULT_CHUNK_SIZE_WORDS} words (~{int(DEFAULT_CHUNK_SIZE_WORDS/0.75)} tokens), "
          f"overlap={DEFAULT_OVERLAP_WORDS} words (~{int(DEFAULT_OVERLAP_WORDS/0.75)} tokens)")
    print()

    all_chunks = []
    topics = [d for d in os.listdir(KNOWLEDGE_DIR) if os.path.isdir(os.path.join(KNOWLEDGE_DIR, d))]

    if not topics:
        print("ERROR: No topics found in knowledge/ directory!")
        return False

    errors = []
    total_chunks = 0

    for topic in sorted(topics):
        topic_path = os.path.join(KNOWLEDGE_DIR, topic)
        md_files = [f for f in os.listdir(topic_path) if f.endswith('.md')]

        if not md_files:
            print(f"  [{topic}] WARNING: No .md files found!")
            continue

        for md_file in md_files:
            file_path = os.path.join(topic_path, md_file)
            chunks = chunk_document(file_path, topic=topic)

            print(f"  [{topic}/{md_file}] -> {len(chunks)} chunks produced")

            for i, chunk in enumerate(chunks):
                # Check 1: Not empty
                text = chunk.get("text", "").strip()
                if not text:
                    errors.append(f"  ERROR: {topic}/{md_file} chunk #{i} is empty!")
                    continue

                word_count = len(text.split())

                # Check 2: Word count within bounds
                max_allowed = DEFAULT_CHUNK_SIZE_WORDS + 10  # small buffer
                if word_count > max_allowed:
                    errors.append(
                        f"  ERROR: {topic}/{md_file} chunk #{i} too large: "
                        f"{word_count} words (max {max_allowed})"
                    )

                # Check 3: All required metadata fields present
                metadata = chunk.get("metadata", {})
                missing = REQUIRED_METADATA_FIELDS - set(metadata.keys())
                if missing:
                    errors.append(
                        f"  ERROR: {topic}/{md_file} chunk #{i} missing metadata fields: {missing}"
                    )

                # Check 4: No empty metadata values
                for field in REQUIRED_METADATA_FIELDS:
                    val = metadata.get(field, "")
                    if not val or str(val).strip() == "":
                        errors.append(
                            f"  ERROR: {topic}/{md_file} chunk #{i} has empty value for '{field}'"
                        )

                all_chunks.append(chunk)

            total_chunks += len(chunks)

    print()
    print(f"Total chunks produced: {total_chunks}")

    if errors:
        print(f"\n{len(errors)} ERRORS found:")
        for err in errors:
            print(err)
        return False
    else:
        print("All chunks pass metadata and size validation!")
        # Print a sample chunk for inspection
        if all_chunks:
            sample = all_chunks[0]
            print("\n--- SAMPLE CHUNK ---")
            print(f"Text preview: {sample['text'][:200]}...")
            print(f"Metadata: {json.dumps(sample['metadata'], indent=2)}")
        return True


def validate_embedding():
    print()
    print("=" * 60)
    print("PHASE 5 VALIDATION: Embedding Generation")
    print("=" * 60)

    try:
        from services.embedder import get_embedding
        test_text = "What is the useEffect hook in React and how does the cleanup function work?"
        print(f"Generating embedding for sample text...")
        embedding = get_embedding(test_text, is_query=True)

        dim = len(embedding)
        print(f"Embedding dimension: {dim}")
        if dim != 384:
            print(f"ERROR: Expected 384 dimensions (BAAI/bge-small-en-v1.5), got {dim}")
            return False

        # Check normalized (magnitude ≈ 1.0)
        magnitude = sum(x**2 for x in embedding) ** 0.5
        print(f"Embedding magnitude (should be ~1.0): {magnitude:.6f}")
        if not (0.99 <= magnitude <= 1.01):
            print("WARNING: Embedding is not normalized (magnitude != 1.0)")

        print("Embedding validation PASSED!")
        return True

    except Exception as e:
        print(f"ERROR during embedding: {e}")
        return False


if __name__ == "__main__":
    chunk_ok = validate_chunking()
    embed_ok = validate_embedding()

    print()
    print("=" * 60)
    print("FINAL RESULT")
    print("=" * 60)
    print(f"Phase 3 & 4 (Chunking):    {'PASS' if chunk_ok else 'FAIL'}")
    print(f"Phase 5 (Embedding):        {'PASS' if embed_ok else 'FAIL'}")
    if chunk_ok and embed_ok:
        print("\nAll phases validated. Ready to run ingestion!")
    else:
        print("\nFix the errors above before running ingestion.")
    print("=" * 60)
