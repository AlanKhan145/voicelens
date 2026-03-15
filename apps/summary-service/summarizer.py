import asyncio
import logging
import os

import tiktoken
from langchain_community.llms import Ollama
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

from prompt_templates import (
    CHUNK_SUMMARY_PROMPT,
    CHUNK_TOKEN_LIMIT,
    FINAL_SUMMARY_PROMPT,
    MAX_PARALLEL_CHUNKS,
)
from schemas import SummaryResult, TranscriptSegment

logger = logging.getLogger(__name__)


class MapReduceSummarizer:
    def __init__(self) -> None:
        api_key = os.getenv("OPENAI_API_KEY", "")
        self.primary_llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0.3,
            max_tokens=1000,
            api_key=api_key,
        )
        self.fallback_llm = Ollama(
            model="llama3:8b",
            base_url=os.getenv("OLLAMA_URL", "http://ollama:11434"),
            temperature=0.3,
        )
        self.cheap_llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.3,
            max_tokens=500,
            api_key=api_key,
        )
        try:
            self.encoder = tiktoken.encoding_for_model("gpt-4o")
        except Exception:
            self.encoder = tiktoken.get_encoding("cl100k_base")
        self.semaphore = asyncio.Semaphore(MAX_PARALLEL_CHUNKS)

    def count_tokens(self, text: str) -> int:
        return len(self.encoder.encode(text))

    def split_transcript_into_chunks(
        self,
        segments: list[TranscriptSegment],
        max_tokens: int = CHUNK_TOKEN_LIMIT,
    ) -> list[str]:
        chunks: list[str] = []
        current_chunk_lines: list[str] = []
        current_tokens = 0
        for seg in segments:
            line = f"[{seg.speaker_id}] {seg.text}"
            line_tokens = self.count_tokens(line)
            if current_tokens + line_tokens > max_tokens and current_chunk_lines:
                chunks.append("\n".join(current_chunk_lines))
                current_chunk_lines = [line]
                current_tokens = line_tokens
            else:
                current_chunk_lines.append(line)
                current_tokens += line_tokens
        if current_chunk_lines:
            chunks.append("\n".join(current_chunk_lines))
        return chunks

    async def summarize_chunk(self, chunk_text: str) -> str:
        async with self.semaphore:
            token_count = self.count_tokens(chunk_text)
            llm = self.cheap_llm if token_count < 500 else self.primary_llm
            try:
                prompt = CHUNK_SUMMARY_PROMPT.format(transcript=chunk_text)
                response = await llm.ainvoke([HumanMessage(content=prompt)])
                return response.content if hasattr(response, "content") else str(response)
            except Exception as e:
                logger.warning("OpenAI failed, using Ollama: %s", e)
                prompt = CHUNK_SUMMARY_PROMPT.format(transcript=chunk_text)
                try:
                    result = await asyncio.to_thread(
                        self.fallback_llm.invoke, prompt
                    )
                    return result.content if hasattr(result, "content") else str(result)
                except Exception:
                    return chunk_text[:200] + "..."

    async def summarize_full_transcript(
        self, segments: list[TranscriptSegment]
    ) -> SummaryResult:
        chunks = self.split_transcript_into_chunks(segments)
        if not chunks:
            return SummaryResult()
        logger.info("Summarizing %d chunks in parallel", len(chunks))
        intermediate_summaries = await asyncio.gather(
            *[self.summarize_chunk(c) for c in chunks]
        )
        combined = "\n\n---\n\n".join(
            f"Đoạn {i+1}:\n{s}" for i, s in enumerate(intermediate_summaries)
        )
        final_prompt = FINAL_SUMMARY_PROMPT.format(
            intermediate_summaries=combined
        )
        try:
            response = await self.primary_llm.ainvoke(
                [HumanMessage(content=final_prompt)]
            )
            final_summary_md = (
                response.content if hasattr(response, "content") else str(response)
            )
        except Exception as e:
            logger.warning("OpenAI final failed, using Ollama: %s", e)
            try:
                result = await asyncio.to_thread(
                    self.fallback_llm.invoke, final_prompt
                )
                final_summary_md = (
                    result.content if hasattr(result, "content") else str(result)
                )
            except Exception:
                final_summary_md = combined[:500]
        return self._parse_summary_markdown(final_summary_md)

    def _parse_summary_markdown(self, md_text: str) -> SummaryResult:
        overview = ""
        key_points: list[str] = []
        action_items: list[str] = []
        decisions: list[str] = []
        section = None
        for line in md_text.split("\n"):
            if "## 📋 Overview" in line or "## Overview" in line:
                section = "overview"
                continue
            if "## 🔑 Key Points" in line or "## Key Points" in line:
                section = "key_points"
                continue
            if "## ✅ Action Items" in line or "## Action Items" in line:
                section = "action_items"
                continue
            if "## 🎯 Decisions" in line or "## Decisions" in line:
                section = "decisions"
                continue
            if line.startswith("## ") and section:
                section = None
            if section == "overview" and line.strip():
                overview = line.strip()
                section = None
            elif section == "key_points" and line.strip().startswith("-"):
                key_points.append(line.strip().lstrip("- ").strip())
            elif section == "action_items" and line.strip().startswith("-"):
                action_items.append(line.strip().lstrip("- ").strip())
            elif section == "decisions" and line.strip().startswith("-"):
                decisions.append(line.strip().lstrip("- ").strip())
        return SummaryResult(
            overview=overview,
            key_points=key_points,
            action_items=action_items,
            decisions=decisions,
            full_markdown=md_text,
        )


_summarizer: MapReduceSummarizer | None = None


def get_summarizer() -> MapReduceSummarizer:
    global _summarizer
    if _summarizer is None:
        _summarizer = MapReduceSummarizer()
    return _summarizer
