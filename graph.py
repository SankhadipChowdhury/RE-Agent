from langgraph.graph import StateGraph, END
from state import ReverseState
from planner import planner_node
from tool_executer import tool_executor_node
from reasoner import reasoner_node
from flag_hunter import flag_hunter_node
from flag_verifier import flag_verifier_node

workflow=StateGraph(ReverseState)

workflow.add_node("planner",planner_node)
workflow.add_node("tool_executor",tool_executor_node)
workflow.add_node("reasoner",reasoner_node)
workflow.add_node("flag_hunter",flag_hunter_node)
workflow.add_node("flag_verifier",flag_verifier_node)

workflow.set_entry_point("planner")

workflow.add_edge("planner","tool_executor")
workflow.add_edge("tool_executor","reasoner")
workflow.add_edge("reasoner","flag_hunter")
workflow.add_edge("flag_hunter","flag_verifier")

# After verification: if binary confirmed the flag → done
#                     if rejected (false flag) or no flag found → keep searching
def should_continue(state):
    if state["solved"] and state.get("flag"):
        return "done"
    return "continue"

workflow.add_conditional_edges(
    "flag_verifier",
    should_continue,
    {
        "continue": "planner",
        "done": END
    }
)

graph=workflow.compile()
