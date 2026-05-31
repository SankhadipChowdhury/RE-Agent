from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Literal
import re
from llm_json_parser import parse_llm_json

load_dotenv()

llm = ChatGroq(
    model="qwen/qwen3-32b",
    temperature=0
)

TOOLS = [
    "extract_strings",
    "run_checksec",
    "file_info",
    "get_registers",
    "dump_stack",
    "disassemble_function",
    "ghidra_analyze"
]

class ToolPlan(BaseModel):
    tool: Literal[
        "extract_strings",
        "run_checksec",
        "file_info",
        "get_registers",
        "dump_stack",
        "disassemble_function",
        "ghidra_analyze"
    ]
    reason: str

def planner_node(state):
    prompt = f"""
You are an expert reverse engineering planner.

Available analysis capabilities (choose one):
{TOOLS}

Current facts:
{state["facts"]}

Current hypotheses:
{state["hypotheses"]}

Already executed tools:
{list(state["tool_outputs"].keys())}

Respond with ONLY a JSON object with fields 'tool' (the name of the next capability to run) and 'reason' (your reasoning).
"""
    print("\n==============Planner Node===============")
    try:
        raw_msg = llm.invoke([HumanMessage(content=prompt)])

        # Capture thinking from additional_kwargs or inline <think> tags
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

        data = parse_llm_json(raw_msg.content, required_keys=["tool", "reason"])
        tool_plan = ToolPlan(**data)
    except Exception as e:
        print(f"Structured output failed: {e}")
        tool_plan = ToolPlan(tool="extract_strings", reason="fallback")

    state["next_tool"] = tool_plan.tool
    print(f"Planner decided to use tool: {state['next_tool']} because: {tool_plan.reason}")
    state["analysis_notes"].append(tool_plan.reason)
    return state