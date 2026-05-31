from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv
import re
from llm_json_parser import parse_llm_json

load_dotenv()

llm = ChatGroq(
    model="qwen/qwen3-32b",
    temperature=0
)

def reasoner_node(state):
    # Build truncated tool output content for the prompt
    tool_output_summary = ""
    for tool_name, output in state["tool_outputs"].items():
        trimmed = output[:2000] if len(output) > 2000 else output
        tool_output_summary += f"\n--- {tool_name} ---\n{trimmed}\n"

    prompt = f"""
You are a reverse engineering reasoning engine analyzing a binary.

Current facts:
{state["facts"]}

Current hypotheses:
{state["hypotheses"]}

Current candidate passwords:
{state["candidate_passwords"]}

Tool outputs:
{tool_output_summary}

Analyze the tool outputs and respond with ONLY a JSON object (no extra text) containing:
- "hypotheses": list of new hypotheses about the binary's behavior, protection mechanisms, or flag location
- "facts": list of concrete facts extracted (e.g. "binary is 64-bit ELF", "strcmp found", "stack canary enabled", "hardcoded string found")
- "candidate_passwords": list of any strings that could be passwords or flags (from strings output, decompiled code, etc.)

Only add NEW items not already in the current lists. Keep each item concise.
"""
    print("\n==============Reasoner Node===============")
    try:
        raw_msg = llm.invoke([HumanMessage(content=prompt)])

        # Capture thinking — Qwen3 may put it in additional_kwargs OR inline in content
        thinking = (
            raw_msg.additional_kwargs.get("reasoning_content")
            or raw_msg.additional_kwargs.get("thinking")
            or ""
        )
        if not thinking:
            think_match = re.search(r"<think>(.*?)</think>", raw_msg.content, re.DOTALL)
            if think_match:
                thinking = think_match.group(1).strip()
        if thinking:
            print("--- LLM Thinking ---")
            print(thinking[:500])
            print("--------------------")

        data = parse_llm_json(
            raw_msg.content,
            required_keys=["hypotheses", "facts", "candidate_passwords"]
        )
    except Exception as e:
        print(f"Reasoner structured output failed: {e}")
        return state

    for h in data.get("hypotheses", []):
        print(f"  Hypothesis: {h}")
        state["hypotheses"].append(h)

    for f in data.get("facts", []):
        print(f"  Fact: {f}")
        if f not in state["facts"]:
            state["facts"].append(f)

    for p in data.get("candidate_passwords", []):
        print(f"  Candidate: {p}")
        if p not in state["candidate_passwords"]:
            state["candidate_passwords"].append(p)

    return state