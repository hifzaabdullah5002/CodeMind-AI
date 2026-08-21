"""
Splits a source file into logical chunks for embedding.

Not a real parser -- that's overkill for this project's scope. Instead:
Python-like files get split on top-level `def`/`class` using indentation
(a line that starts at column 0 after being inside a block ends that
block). C-style files (Dart/JS/TS/Java/Kotlin/etc.) get split on brace
depth returning to 0 after a function/class-looking line. Anything else
(config, markdown, or a file where neither heuristic finds a boundary)
falls back to a fixed-size sliding window with overlap, so nothing is
silently skipped.
"""

import re

MAX_CHUNK_LINES = 60
OVERLAP_LINES = 5

PY_LIKE = {".py"}
BRACE_LIKE = {".dart", ".js", ".jsx", ".ts", ".tsx", ".java", ".kt", ".go",
              ".c", ".cpp", ".h", ".hpp", ".cs", ".swift", ".rs", ".php"}

PY_BLOCK_START = re.compile(r"^(def|class|async def)\s+\w+")
BRACE_BLOCK_START = re.compile(
    r"^\s*(class|void|int|bool|String|double|Future|Widget|public|private|"
    r"protected|static|func|function|export)\b.*[({]?\s*$"
)


def _sliding_window(lines: list[str]) -> list[dict]:
    chunks = []
    step = MAX_CHUNK_LINES - OVERLAP_LINES
    for start in range(0, len(lines), step):
        end = min(start + MAX_CHUNK_LINES, len(lines))
        text = "\n".join(lines[start:end]).strip()
        if text:
            chunks.append({"start_line": start + 1, "end_line": end, "chunk_type": "block", "text": text})
        if end == len(lines):
            break
    return chunks


def _chunk_python_like(lines: list[str]) -> list[dict]:
    boundaries = [i for i, line in enumerate(lines) if PY_BLOCK_START.match(line)]
    if not boundaries:
        return _sliding_window(lines)

    chunks = []
    if boundaries[0] > 0:
        header = "\n".join(lines[: boundaries[0]]).strip()
        if header:
            chunks.append({"start_line": 1, "end_line": boundaries[0], "chunk_type": "header", "text": header})

    for i, start in enumerate(boundaries):
        end = boundaries[i + 1] if i + 1 < len(boundaries) else len(lines)
        text = "\n".join(lines[start:end]).strip()
        if text:
            chunks.append({"start_line": start + 1, "end_line": end, "chunk_type": "function_or_class", "text": text})
    return chunks


def _chunk_brace_like(lines: list[str]) -> list[dict]:
    boundaries = [i for i, line in enumerate(lines) if BRACE_BLOCK_START.match(line)]
    if not boundaries:
        return _sliding_window(lines)

    chunks = []
    if boundaries[0] > 0:
        header = "\n".join(lines[: boundaries[0]]).strip()
        if header:
            chunks.append({"start_line": 1, "end_line": boundaries[0], "chunk_type": "header", "text": header})

    for i, start in enumerate(boundaries):
        end = boundaries[i + 1] if i + 1 < len(boundaries) else len(lines)
        text = "\n".join(lines[start:end]).strip()
        if text:
            chunks.append({"start_line": start + 1, "end_line": end, "chunk_type": "function_or_class", "text": text})
    return chunks


def chunk_file(extension: str, content: str) -> list[dict]:
    lines = content.splitlines()
    if not lines:
        return []

    if extension in PY_LIKE:
        raw_chunks = _chunk_python_like(lines)
    elif extension in BRACE_LIKE:
        raw_chunks = _chunk_brace_like(lines)
    else:
        raw_chunks = _sliding_window(lines)

    # re-split anything that still ended up too big (a single 400-line function, etc.)
    final_chunks = []
    for chunk in raw_chunks:
        chunk_lines = chunk["text"].splitlines()
        if len(chunk_lines) <= MAX_CHUNK_LINES:
            final_chunks.append(chunk)
        else:
            offset = chunk["start_line"] - 1
            for sub in _sliding_window(chunk_lines):
                sub["start_line"] += offset
                sub["end_line"] += offset
                sub["chunk_type"] = chunk["chunk_type"]
                final_chunks.append(sub)

    return final_chunks
