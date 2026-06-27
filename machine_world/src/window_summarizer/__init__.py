"""Window Summarization — Layer 6 (RFC-002). Independent from the simulator."""

from window_summarizer.summarizer import summarize_samples
from window_summarizer.types import OperationalSummary, WindowSummary

__all__ = ["OperationalSummary", "WindowSummary", "summarize_samples"]
