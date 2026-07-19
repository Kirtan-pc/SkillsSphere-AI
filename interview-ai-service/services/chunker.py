import os
import re

# Token approximation: 1 token ≈ 0.75 words (GPT-style BPE tokenizer average)
# To target 500-700 tokens: 500/0.75 = 667 words, 700/0.75 = 933 words
# We target 600 tokens => ~450 words (conservative, avoids over-chunking)
# Overlap of 75-100 tokens => ~60-75 words. We use 75.
DEFAULT_CHUNK_SIZE_WORDS = 450
DEFAULT_OVERLAP_WORDS = 75


def clean_text(text: str) -> str:
    """Remove unnecessary formatting while preserving headings and structure."""
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    # Normalize duplicate whitespaces but preserve single spaces/newlines
    text = re.sub(r'[ \t]+', ' ', text)
    # Collapse more than 2 consecutive newlines into 2
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def parse_document_metadata(content: str) -> dict:
    """
    Parse structured metadata from the document header.

    Looks for lines like:
        Source: Official React Documentation
        Topic: React
        Difficulty: Beginner to Advanced
    Returns a dict with 'source', 'topic', 'difficulty' keys.
    """
    metadata = {
        "source": "Curated Technical Notes",
        "topic": "General",
        "difficulty": "Intermediate",
    }

    # Only scan the first 20 lines for the metadata block
    header_lines = content.split('\n')[:20]

    for line in header_lines:
        line = line.strip()
        if line.lower().startswith('source:'):
            metadata['source'] = line.split(':', 1)[1].strip()
        elif line.lower().startswith('topic:'):
            metadata['topic'] = line.split(':', 1)[1].strip()
        elif line.lower().startswith('difficulty:'):
            metadata['difficulty'] = line.split(':', 1)[1].strip()

    return metadata


def infer_section_difficulty(subtopic: str, doc_difficulty: str, section_index: int, total_sections: int) -> str:
    """
    Infer per-section difficulty based on position within the document
    and keyword presence in subtopic name.
    Documents are generally structured from simple to complex.
    """
    # Keywords that suggest advanced content
    advanced_keywords = [
        'fiber', 'reconciliation', 'virtual dom', 'concurrent', 'scheduler',
        'optimization', 'performance', 'advanced', 'internals', 'worker',
        'sharding', 'consensus', 'distributed', 'aggregation', 'transaction',
        'dynamic programming', 'graph', 'heap', 'topological'
    ]
    beginner_keywords = [
        'introduction', 'what is', 'basics', 'overview', 'getting started',
        'install', 'setup', 'hello world', 'simple', 'basic'
    ]

    subtopic_lower = subtopic.lower()

    if any(kw in subtopic_lower for kw in advanced_keywords):
        return "Advanced"
    if any(kw in subtopic_lower for kw in beginner_keywords):
        return "Beginner"

    # Fall back to position-based inference
    ratio = section_index / max(total_sections, 1)
    if ratio < 0.33:
        # First third: beginner/intro level
        parts = doc_difficulty.split(' to ')
        return parts[0].strip() if parts else doc_difficulty
    elif ratio > 0.66:
        # Last third: advanced level
        parts = doc_difficulty.split(' to ')
        return parts[-1].strip() if parts else doc_difficulty
    else:
        return "Intermediate"


def chunk_document(file_path: str, topic: str,
                   chunk_size: int = DEFAULT_CHUNK_SIZE_WORDS,
                   overlap: int = DEFAULT_OVERLAP_WORDS):
    """
    Reads a document, extracts metadata from its header, cleans it,
    and splits it into semantic chunks using section headers.

    Chunk size targets 500-700 tokens (≈ 450 words at ~0.75 words/token).
    Overlap targets 75-100 tokens (≈ 75 words).

    Each chunk includes full metadata:
      - topic, subtopic, difficulty, source, section
    """
    if not os.path.exists(file_path):
        return []

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    # --- Parse document-level metadata from header ---
    doc_meta = parse_document_metadata(content)
    # Override topic from function argument (ingestion.py passes directory name)
    if topic:
        doc_meta['topic'] = topic

    source = doc_meta['source']
    doc_difficulty = doc_meta['difficulty']
    file_name = os.path.basename(file_path)

    # --- Split by section headers (## or ###) ---
    # This preserves headings as part of each chunk for better context
    sections = re.split(r'\n(?=#{1,3}\s+)', content)

    # Filter out the metadata header block (first section before any ##)
    # by skipping sections that are pure metadata lines
    meaningful_sections = []
    for sec in sections:
        sec = sec.strip()
        if not sec:
            continue
        # Skip if it's only metadata lines (Source:, Topic:, Difficulty: lines)
        non_meta_lines = [
            l for l in sec.split('\n')
            if l.strip() and not re.match(
                r'^(source|topic|difficulty|---)\s*:', l.strip(), re.IGNORECASE
            ) and l.strip() != '---'
        ]
        if non_meta_lines:
            meaningful_sections.append(sec)

    total_sections = len(meaningful_sections)
    chunks = []

    for section_index, section in enumerate(meaningful_sections):
        section = section.strip()
        if not section:
            continue

        # Extract the subtopic from the first header line
        first_line = section.split('\n')[0]
        if first_line.startswith('#'):
            # Clean: remove leading #, numbers like "1.", strip whitespace
            subtopic = re.sub(r'^#{1,3}\s+', '', first_line)
            subtopic = re.sub(r'^\d+\.\s+', '', subtopic).strip()
        else:
            subtopic = "General"

        # Determine per-section difficulty
        section_difficulty = infer_section_difficulty(
            subtopic, doc_difficulty, section_index, total_sections
        )

        # Build shared metadata for all chunks in this section
        chunk_metadata = {
            "topic": doc_meta['topic'],
            "subtopic": subtopic,
            "difficulty": section_difficulty,
            "source": source,
            "section": file_name,
        }

        words = section.split()
        word_count = len(words)

        if word_count <= chunk_size:
            # Section fits in a single chunk
            chunks.append({
                "text": clean_text(section),
                "metadata": chunk_metadata,
            })
        else:
            # Split large sections with overlap
            start = 0
            chunk_idx = 1
            while start < len(words):
                end = min(start + chunk_size, len(words))
                chunk_words = words[start:end]
                chunk_text = " ".join(chunk_words)

                # Prepend subtopic context so each sub-chunk is self-contained
                chunks.append({
                    "text": clean_text(
                        f"## {subtopic} (Part {chunk_idx})\n\n{chunk_text}"
                    ),
                    "metadata": {**chunk_metadata},
                })

                start += (chunk_size - overlap)
                chunk_idx += 1
                if end == len(words):
                    break

    return chunks
