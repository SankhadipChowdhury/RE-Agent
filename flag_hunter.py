import re
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv
from llm_json_parser import parse_llm_json

load_dotenv()

llm = ChatGroq(
    model="qwen/qwen3-32b",
    temperature=0
)

_FLAG_PATTERN = re.compile(
    r'[A-Za-z0-9_]+\{[^}]{1,100}\}',  # matches CTF{...}, FLAG{...}, picoCTF{...}, etc.
)
_FALSE_FLAG_PATTERN = re.compile(r'CTFlearnIs_This_A_False_Flag', re.IGNORECASE)

def _smart_trim(tool_name: str, output: str, head: int = 2000, context: int = 300) -> str:
    """
    Return a context-window-safe version of a tool output that guarantees
    any flag-like patterns are always included.

    Strategy:
      1. Collect all lines containing flag-like patterns (the important bits).
      2. Prepend the first `head` chars of the output (metadata, function names, etc.).
      3. If no flag patterns exist, just return the first `head` chars.
    """
    # Find all flag-candidate spans with surrounding context
    flag_snippets = []
    for m in _FLAG_PATTERN.finditer(output):
        if _FALSE_FLAG_PATTERN.search(m.group()):
            continue  # skip known false flags
        start = max(0, m.start() - context)
        end   = min(len(output), m.end() + context)
        flag_snippets.append(output[start:end])

    head_section = output[:head]

    if flag_snippets:
        combined = head_section + "\n...\n[FLAG CANDIDATE REGIONS]\n" + "\n---\n".join(flag_snippets)
        print(f"  [{tool_name}] Flag pattern found — injecting {len(flag_snippets)} region(s) into prompt")
        return combined

    # No flag pattern found — safe to truncate
    if len(output) > head:
        return head_section + "\n...[truncated]..."
    return output


def flag_hunter_node(state):
    print("\n==============Flag Hunter Node===============")

    # Smart-trim each tool output: never truncate away a flag candidate
    truncated_outputs = {
        tool: _smart_trim(tool, output)
        for tool, output in state["tool_outputs"].items()
    }

    false_flags = state.get("false_flags", [])

    prompt = f"""
You are an expert CTF reverse engineering flag hunter.

Your job is to scan all available tool outputs and determine if a flag is present.

Flags often look like: CTFlearn{{...}},
or any variation with curly braces but remember that it will not always present in one single line , 
somtimes it may be breaked into multiple lines. They may also be hidden in strings, 
decompiled code, disassembly comments, or encoded data.

The following flags have already been tested and CONFIRMED FALSE by running the binary.
Do NOT report any of these again:
{false_flags}

Tool outputs:
{truncated_outputs}

Current candidate passwords:
{state["candidate_passwords"]}

Current facts:
{state["facts"]}

Respond with ONLY a JSON object (no extra text) with these exact keys:
- "found": true if you found a flag, false otherwise
- "flag": the exact flag string if found, empty string otherwise
- "reasoning": brief explanation of what you found or why no flag was found
"""

    try:
        raw_msg = llm.invoke([HumanMessage(content=prompt)])

        # Capture thinking — Qwen3 may put it in additional_kwargs OR inline in content
        thinking = (
            raw_msg.additional_kwargs.get("reasoning_content")
            or raw_msg.additional_kwargs.get("thinking")
            or ""
        )
        if not thinking:
            # Fallback: extract <think>...</think> directly from content
            think_match = re.search(r"<think>(.*?)</think>", raw_msg.content, re.DOTALL)
            if think_match:
                thinking = think_match.group(1).strip()

        if thinking:
            print("--- LLM Thinking ---")
            print(thinking[:500])
            print("--------------------")

        data = parse_llm_json(
            raw_msg.content,
            required_keys=["found", "flag", "reasoning"]
        )
        found     = bool(data.get("found", False))
        flag      = str(data.get("flag", ""))
        reasoning = str(data.get("reasoning", ""))

    except Exception as e:
        print(f"Flag hunter failed: {e}")
        print(f"Raw model output was:\n{raw_msg.content[:500]}" if 'raw_msg' in locals() else "")
        return state

    print(f"Flag found: {found}")
    print(f"Reasoning: {reasoning}")

    if found and flag:
        print(f"FLAG: {flag}")
        state["solved"] = True
        state["flag"] = flag
        state["facts"].append(f"Flag recovered by flag_hunter: {flag}")

    return state
