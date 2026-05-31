r"""
Shared JSON extraction utility for thinking models (Qwen3, DeepSeek-R1, etc.)

Problem: Qwen3 often outputs raw reasoning text directly in `content` with no
<think> tags, followed by the actual JSON at the end. A greedy regex like
`\{.*\}` with DOTALL matches from the FIRST `{` in the reasoning all the way to
the LAST `}`, producing garbage instead of the JSON object.

Solution: Use brace-balanced extraction to find ALL top-level `{...}` blocks,
then try them from LAST to FIRST (JSON is always at the end of the output).
"""

import json
import re
import ast


def _extract_all_objects(text: str) -> list[str]:
    """
    Walk the text character by character and collect every top-level {...} block
    using brace counting. Returns blocks in order of appearance.
    """
    objects = []
    depth = 0
    start = None
    for i, ch in enumerate(text):
        if ch == '{':
            if depth == 0:
                start = i
            depth += 1
        elif ch == '}':
            if depth > 0:
                depth -= 1
                if depth == 0 and start is not None:
                    objects.append(text[start:i + 1])
                    start = None
    return objects


def _try_parse(raw: str) -> dict | None:
    """Try json.loads then ast.literal_eval. Return dict or None."""
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass
    try:
        result = ast.literal_eval(raw)
        if isinstance(result, dict):
            return result
    except (ValueError, SyntaxError):
        pass
    return None


def parse_llm_json(text: str, required_keys: list[str] | None = None) -> dict:
    """
    Extract and parse the JSON object from an LLM response.

    Steps:
      1. Strip <think>...</think> blocks (when tags ARE present)
      2. Strip markdown code fences
      3. Find ALL top-level {...} blocks via brace counting
      4. Try each block from LAST to FIRST (JSON is at the end of the output)
      5. If required_keys provided, skip blocks that are missing those keys

    Raises ValueError if no valid JSON object is found.
    """
    # Step 1: strip <think> blocks when present
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()

    # Step 2: strip markdown fences
    text = re.sub(r"```(?:json)?```?", "", text).strip()

    # Step 3: find all top-level {...} blocks
    candidates = _extract_all_objects(text)

    if not candidates:
        raise ValueError(f"No {{...}} block found in output:\n{text[:500]}")

    # Step 4 & 5: try from last to first, check required keys
    for raw in reversed(candidates):
        data = _try_parse(raw)
        if data is None:
            continue
        if required_keys and not all(k in data for k in required_keys):
            continue
        return data

    raise ValueError(
        f"Found {len(candidates)} {{...}} block(s) but none matched the expected schema.\n"
        f"Last candidate:\n{candidates[-1][:500]}"
    )
