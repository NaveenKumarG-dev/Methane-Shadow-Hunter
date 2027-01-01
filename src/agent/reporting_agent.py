"""
Autonomous Compliance Audit Reporting Agent.

Uses LangChain + Ollama (local) to generate formal
compliance audit reports for identified methane-emitting facilities.
"""

import json
from datetime import datetime
from src.containment import suspended
from typing import Any, Optional
from dataclasses import dataclass

from src.agent.prompts import SYSTEM_PROMPT, REPORT_TEMPLATE, SEARCH_INTEL_TEMPLATE
from src.agent.tools import facility_lookup, get_emission_data, search_regulations
from src.agent.gemini_service import GeminiSearchService


@dataclass
class AuditReport:
    """A generated compliance audit report."""
    report_id: str
    facility_id: str
    facility_name: str
    operator: str
    emission_rate_kg_hr: float
    report_markdown: str
    risk_level: str
    timestamp: str
    llm_analysis: Optional[str] = None


class ComplianceAuditAgent:
    """
    LLM-based agent that generates compliance audit reports.

    Uses two LLM backends:
      - Ollama (local)  → analysing emission data and drafting report text
      - Gemini (cloud)  → live Google Search for facility owner / compliance intel
                          (activated when emission_rate >= gemini_search_threshold_kg_hr)

    The primary report-drafting LLM is selected via ``llm_provider``:
      - ``"ollama"`` (default) → uses ChatOllama (local, private)
      - ``"gemini"``           → uses ChatGoogleGenerativeAI (cloud, no search tools
                                 bound – search is handled separately by GeminiSearchService)

    Falls back to template-based reports if the chosen LLM is unavailable.
    Gemini search enrichment is silently skipped if no API key is provided.
    """

    @suspended
    def __init__(
        self,
        model: str = "llama3:8b",
        base_url: str = "http://localhost:11434",
        api_key: str = "",  # unused, kept for signature compatibility
        gemini_api_key: str = "",
        gemini_model: str = "gemini-2.0-flash",
        gemini_search_threshold_kg_hr: float = 25.0,
        llm_provider: str = "ollama",
    ):
        self.model = model
        self.base_url = base_url
        self.llm_provider = llm_provider  # "ollama" | "gemini"
        self._llm: Optional[Any] = None
        # Web-search enrichment service for owner/compliance intelligence.
        self._gemini = GeminiSearchService(
            api_key=gemini_api_key,
            model=gemini_model,
            provider=llm_provider,
            ollama_model=model,
            ollama_base_url=base_url,
        )
        self.gemini_search_threshold_kg_hr = gemini_search_threshold_kg_hr

    def _init_llm(self) -> bool:
        """Initialise the chosen LLM backend (Ollama or Gemini) via LangChain."""
        if self._llm is not None:
            return True
        if self.llm_provider == "gemini":
            return self._init_gemini_llm()
        return self._init_ollama_llm()

    def _init_ollama_llm(self) -> bool:
        """Connect to local Ollama via LangChain ChatOllama."""
        try:
            from langchain_ollama import ChatOllama  # noqa: PLC0415

            # Invoke through Any to avoid strict signature drift across
            # langchain-ollama versions while keeping runtime kwargs intact.
            chat_ollama_cls: Any = ChatOllama
            llm = chat_ollama_cls(
                model=self.model,
                base_url=self.base_url,
                temperature=0.3,
            )
            # Quick connectivity test
            llm.invoke("test")
            self._llm = llm
            print(f"[Agent] Connected to Ollama ({self.model} @ {self.base_url})")
            return True
        except Exception as e:
            print(f"[Agent] Ollama not available: {e}")
            print("[Agent] Will use template-based reports instead.")
            self._llm = None
            return False

    def _init_gemini_llm(self) -> bool:
        """Connect to Gemini via LangChain ChatGoogleGenerativeAI (no search tools bound)."""
        if not self._gemini.api_key:
            print("[Agent] LLM_PROVIDER=gemini but GEMINI_API_KEY is not set.")
            print("[Agent] Will use template-based reports instead.")
            return False
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI  # noqa: PLC0415
            # NOTE: No search tools bound here – this instance is for report
            # analysis only.  Search grounding is handled by GeminiSearchService.
            self._llm = ChatGoogleGenerativeAI(
                model=self._gemini.model,
                google_api_key=self._gemini.api_key,
                temperature=0.3,
            )
            print(f"[Agent] Connected to Gemini ({self._gemini.model}) as primary LLM.")
            return True
        except ImportError:
            print("[Agent] langchain-google-genai not installed.")
            print("[Agent] Will use template-based reports instead.")
            self._llm = None
            return False
        except Exception as e:
            print(f"[Agent] Gemini LLM init failed: {e}")
            print("[Agent] Will use template-based reports instead.")
            self._llm = None
            return False

    @suspended
    def generate_report(
        self,
        attributed_emission,  # AttributedEmission object
        plume_data=None,      # PlumeObservation object
    ) -> AuditReport:
        """No verified source or signed attribution decision is available."""

    @suspended
    def _build_report(self, *args, **kwargs):
        """Proximity and unverified hypotheses cannot generate identity claims."""

    @suspended
    def generate_batch_reports(
        self, attributed_emissions: list, plume_data_map: Optional[dict] = None
    ) -> list[AuditReport]:
        """Generate reports for multiple emissions."""
        reports = []
        for attr in attributed_emissions:
            plume = plume_data_map.get(attr.plume_id) if plume_data_map else None
            report = self.generate_report(attr, plume)
            reports.append(report)
            print(f"[Agent] Generated report: {report.report_id} | {report.risk_level}")
        return reports
