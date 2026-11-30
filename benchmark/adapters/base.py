"""
Base Adapter Interface for Competitive Search & Intelligence Benchmark.
Enforces strict normalization, precise timing, token tracking, and cost accounting.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import time

class BenchmarkItem(BaseModel):
    title: str = ""
    url: str = ""
    snippet: str = ""
    content: Optional[str] = None
    score: Optional[float] = None
    published_date: Optional[str] = None
    author: Optional[str] = None

class BenchmarkResult(BaseModel):
    provider: str
    query: str
    status: str  # "success" | "failed" | "NOT RUN" | "unsupported"
    latency_ms: float = 0.0
    items: List[BenchmarkItem] = Field(default_factory=list)
    answer: Optional[str] = None
    tokens_used: int = 0
    estimated_cost_usd: float = 0.0
    cost_usd: float = 0.0
    raw_response: Optional[Any] = None
    error_message: Optional[str] = None
    timestamp: float = Field(default_factory=time.time)
    request_id: Optional[str] = None
    provider_used: List[str] = Field(default_factory=list)
    cache: str = "miss"
    response_hash: Optional[str] = None
    reader_answer: Optional[str] = None
    grader_verdict: Optional[str] = None
    grader_rationale: Optional[str] = None
    is_correct: bool = False
    p_at_5: float = 0.0
    mrr: float = 0.0
    ndcg_10: float = 0.0

class BaseAdapter(ABC):
    """Abstract base class for all benchmark providers."""

    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.api_key = api_key
        self.base_url = base_url

    @abstractmethod
    def get_provider_name(self) -> str:
        """Returns the canonical provider identifier."""
        pass

    @abstractmethod
    def is_configured(self) -> bool:
        """Checks if the required API key or credentials are present."""
        pass

    @abstractmethod
    async def search(
        self,
        query: str,
        num_results: int = 5,
        search_depth: str = "basic",
        include_answer: bool = False,
        **kwargs
    ) -> BenchmarkResult:
        """Executes a search query and normalizes the results."""
        pass

    async def extract(
        self,
        urls: List[str],
        **kwargs
    ) -> BenchmarkResult:
        """Extracts main content from one or more URLs. Default unsupported."""
        return BenchmarkResult(
            provider=self.get_provider_name(),
            query=",".join(urls),
            status="unsupported",
            error_message="Content extraction not supported by this provider."
        )

    def _not_configured_result(self, query: str) -> BenchmarkResult:
        return BenchmarkResult(
            provider=self.get_provider_name(),
            query=query,
            status="NOT RUN",
            latency_ms=0.0,
            cost_usd=0.0,
            error_message=f"{self.get_provider_name()} API key is not configured in environment.",
            grader_verdict="NOT RUN",
            grader_rationale="API key missing from environment"
        )
