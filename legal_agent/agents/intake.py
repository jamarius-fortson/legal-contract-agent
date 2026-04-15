"""IntakeAgent — ingests, parses, classifies, and structures contracts."""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from typing import Any

from legal_agent.agents._base import BaseAgent
from legal_agent.config import settings
from legal_agent.graph.state import AgentState
from legal_agent.models import Contract, ContractType


class IntakeAgent(BaseAgent):
    """Phase 1 stub: extracts metadata from raw bytes and builds a Contract object.

    Full implementation (Phase 2) will include:
    - PDF parsing (PyMuPDF)
    - DOCX parsing (python-docx)
    - OCR (PaddleOCR) for scanned images
    - Clause segmentation
    - Defined terms extraction
    - Cross-reference linking
    - Contract type classification
    """

    name = "IntakeAgent"

    async def run(self, state: AgentState) -> dict[str, Any]:
        raw_bytes = state.get("raw_bytes", b"")
        filename = state.get("source_filename", "unknown")

        if not raw_bytes:
            return {"errors": [f"{self.name}: no raw_bytes in state"]}

        # Compute source hash
        source_hash = hashlib.sha256(raw_bytes).hexdigest()

        # Determine file type
        file_type = self._detect_file_type(filename, raw_bytes)

        # Extract text (stub — full parser in Phase 2)
        full_text = self._extract_text_stub(raw_bytes, file_type)

        # Build Contract object
        contract = Contract(
            source_filename=filename,
            source_hash=source_hash,
            file_type=file_type,
            contract_type=ContractType.OTHER,  # Placeholder — classifier in Phase 2
            type_confidence=None,
            full_text=full_text,
            status="draft",
        )

        return {
            "contract": contract,
            "current_stage": "analysis",
        }

    @staticmethod
    def _detect_file_type(filename: str, raw_bytes: bytes) -> str:
        """Detect file type from extension and magic bytes."""
        lower = filename.lower()
        if lower.endswith(".pdf"):
            return "pdf"
        if lower.endswith(".docx"):
            return "docx"
        if lower.endswith((".png", ".jpg", ".jpeg", ".tiff", ".tif")):
            return "image"
        if lower.endswith(".eml") or lower.endswith(".msg"):
            return "email"

        # Magic bytes
        if raw_bytes[:4] == b"%PDF":
            return "pdf"
        if raw_bytes[:4] == b"PK\x03\x04":
            return "docx"

        return "unknown"

    @staticmethod
    def _extract_text_stub(raw_bytes: bytes, file_type: str) -> str:
        """Stub text extraction — returns metadata about the file.

        Replaced by real parsers in Phase 2.
        """
        return (
            f"[IntakeAgent stub] File type: {file_type}, "
            f"Size: {len(raw_bytes)} bytes, "
            f"SHA-256: {hashlib.sha256(raw_bytes).hexdigest()[:16]}"
        )
