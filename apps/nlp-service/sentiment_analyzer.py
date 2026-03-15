import torch
from transformers import pipeline

from schemas import SentimentResult

_sentiment_analyzer: "SentimentAnalyzer | None" = None


class SentimentAnalyzer:
    def __init__(self) -> None:
        device = 0 if torch.cuda.is_available() else -1
        self.sentiment_pipeline = pipeline(
            "sentiment-analysis",
            model="cardiffnlp/twitter-roberta-base-sentiment-latest",
            device=device,
            batch_size=64,
            truncation=True,
            max_length=512,
        )
        self.LABEL_MAP = {
            "positive": "positive",
            "negative": "negative",
            "neutral": "neutral",
            "label": "neutral",
        }

    def analyze_batch(self, texts: list[str]) -> list[SentimentResult]:
        if not texts:
            return []
        texts_clean = [t[:512] if t else "" for t in texts]
        results = self.sentiment_pipeline(texts_clean)
        if isinstance(results, dict):
            results = [results]
        return [
            SentimentResult(
                label=self.LABEL_MAP.get(
                    str(r.get("label", "neutral")).lower(), "neutral"
                ),
                score=round(float(r.get("score", 0.5)), 4),
            )
            for r in results
        ]


def get_sentiment_analyzer() -> SentimentAnalyzer:
    global _sentiment_analyzer
    if _sentiment_analyzer is None:
        _sentiment_analyzer = SentimentAnalyzer()
    return _sentiment_analyzer
