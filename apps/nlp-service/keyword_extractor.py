from keybert import KeyBERT
from keybert.backend import SentenceTransformerBackend

from schemas import Keyword

_keyword_extractor: "KeywordExtractor | None" = None


class KeywordExtractor:
    def __init__(self) -> None:
        self.kw_model = KeyBERT(model=SentenceTransformerBackend("all-MiniLM-L6-v2"))

    def extract(self, text: str, top_k: int = 10) -> list[Keyword]:
        if not text or not text.strip():
            return []
        keywords = self.kw_model.extract_keywords(
            text,
            keyphrase_ngram_range=(1, 3),
            stop_words="english",
            top_n=top_k,
            use_mmr=True,
            diversity=0.5,
        )
        return [
            Keyword(keyword=str(kw), score=round(float(score), 4))
            for kw, score in (keywords or [])
            if score > 0.2
        ]


def get_keyword_extractor() -> KeywordExtractor:
    global _keyword_extractor
    if _keyword_extractor is None:
        _keyword_extractor = KeywordExtractor()
    return _keyword_extractor
