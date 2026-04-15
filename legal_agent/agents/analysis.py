"""AnalysisAgent — extracts material terms, scores risk, flags unusual terms."""

from __future__ import annotations

from typing import Any

from legal_agent.agents._base import BaseAgent
from legal_agent.graph.state import AgentState
from legal_agent.models import TermSheet


class AnalysisAgent(BaseAgent):
    """Phase 1 stub: produces an empty TermSheet placeholder.

    Full implementation (Phase 3) will include:
    - Schema-constrained LLM term extraction
    - Party extraction
    - Date extraction (term, renewal, notice periods)
    - Money extraction (caps, fees, penalties)
    - Obligation extraction
    - Risk scoring with explainable sub-scores
    - Missing-clause detection
    - Unusual-term flagging
    """

    name = "AnalysisAgent"

    async def run(self, state: AgentState) -> dict[str, Any]:
        contract = state.get("contract")
        if not contract:
            return {"errors": [f"{self.name}: no contract in state"]}

        # Stub: empty term sheet
        term_sheet = TermSheet(
            contract_id=contract.id,
        )

        return {
            "term_sheet": term_sheet,
            "current_stage": "playbook",
        }
