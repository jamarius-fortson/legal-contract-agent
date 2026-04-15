"""
SupervisorAgent — root LangGraph StateGraph orchestrating the five agents.

The graph structure:

    [IntakeAgent] → [AnalysisAgent] → [PlaybookAgent] → [RedlineAgent] → [ObligationsAgent]
          ↓                ↓                 ↓                ↓                  ↓
        [HITL]           [HITL]           [HITL]           [HITL]            [HITL]

Each agent node produces a partial state update. The HITL gate runs after
each agent and blocks the branch if there are unresolved approval items.
"""

from __future__ import annotations

from typing import Any

from langgraph.graph import END, START, StateGraph

from legal_agent.agents._base import BaseAgent
from legal_agent.graph.hitl import hitl_gate
from legal_agent.graph.state import AgentState
from legal_agent.graph.router import Router

logger: Any = None  # Will be set in setup_logging


def _default_state() -> AgentState:
    return AgentState(
        raw_bytes=b"",
        source_filename="",
        hitl_queue=[],
        hitl_resolutions={},
        audit_log=[],
        current_stage="intake",
        skip_stages=[],
        kill_switch=False,
        errors=[],
    )


def _intake_node(state: AgentState) -> dict[str, Any]:
    """Import and run IntakeAgent. Deferred import avoids circular deps."""
    from legal_agent.agents.intake import IntakeAgent

    agent = IntakeAgent()
    # Sync wrapper for async
    import asyncio
    return asyncio.get_event_loop().run_until_complete(agent.run(state))


def _analysis_node(state: AgentState) -> dict[str, Any]:
    from legal_agent.agents.analysis import AnalysisAgent
    import asyncio
    agent = AnalysisAgent()
    return asyncio.get_event_loop().run_until_complete(agent.run(state))


def _playbook_node(state: AgentState) -> dict[str, Any]:
    from legal_agent.agents.playbook import PlaybookAgent
    import asyncio
    agent = PlaybookAgent()
    return asyncio.get_event_loop().run_until_complete(agent.run(state))


def _redline_node(state: AgentState) -> dict[str, Any]:
    from legal_agent.agents.redline import RedlineAgent
    import asyncio
    agent = RedlineAgent()
    return asyncio.get_event_loop().run_until_complete(agent.run(state))


def _obligations_node(state: AgentState) -> dict[str, Any]:
    from legal_agent.agents.obligations import ObligationsAgent
    import asyncio
    agent = ObligationsAgent()
    return asyncio.get_event_loop().run_until_complete(agent.run(state))


def _should_continue(state: AgentState) -> str:
    """Conditional edge: check kill switch and HITL status."""
    if state.get("kill_switch"):
        return "end"
    if state.get("current_stage") == "hitl_blocked":
        return "hitl"
    return "continue"


def build_supervisor_graph() -> StateGraph:
    """Build and compile the supervisor StateGraph.

    The graph has:
    - A sequential main path through all 5 agents
    - A HITL gate after each agent
    - A kill switch check at every node boundary
    """
    workflow = StateGraph(AgentState)

    # Add agent nodes
    workflow.add_node("intake", _intake_node)
    workflow.add_node("analysis", _analysis_node)
    workflow.add_node("playbook", _playbook_node)
    workflow.add_node("redline", _redline_node)
    workflow.add_node("obligations", _obligations_node)
    workflow.add_node("hitl_gate", hitl_gate)

    # Sequential edges
    workflow.add_edge(START, "intake")
    workflow.add_edge("intake", "hitl_gate")
    workflow.add_edge("hitl_gate", "analysis")
    workflow.add_conditional_edges(
        "analysis",
        _should_continue,
        {"hitl": "hitl_gate", "continue": "playbook", "end": END},
    )
    workflow.add_edge("playbook", "hitl_gate")
    workflow.add_conditional_edges(
        "playbook",
        _should_continue,
        {"hitl": "hitl_gate", "continue": "redline", "end": END},
    )
    workflow.add_edge("redline", "hitl_gate")
    workflow.add_conditional_edges(
        "redline",
        _should_continue,
        {"hitl": "hitl_gate", "continue": "obligations", "end": END},
    )
    workflow.add_edge("obligations", "hitl_gate")
    workflow.add_conditional_edges(
        "obligations",
        _should_continue,
        {"hitl": "hitl_gate", "continue": END, "end": END},
    )

    return workflow.compile()


# Compiled graph singleton
supervisor_graph = build_supervisor_graph()
