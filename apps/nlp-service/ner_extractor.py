from typing import Any

import torch
from transformers import pipeline

from schemas import Entity

_ner_extractor: "NERExtractor | None" = None


class NERExtractor:
    def __init__(self) -> None:
        device = 0 if torch.cuda.is_available() else -1
        self.ner_pipeline = pipeline(
            "ner",
            model="dslim/bert-large-NER",
            aggregation_strategy="simple",
            device=device,
            batch_size=32,
        )

    def extract(self, texts: list[str]) -> list[list[Entity]]:
        if not texts:
            return []
        results = self.ner_pipeline(texts)
        if isinstance(results[0], dict):
            results = [results]
        entities_list: list[list[Entity]] = []
        for text_results in results:
            text_entities = []
            for r in text_results:
                score = r.get("score", 0)
                if score <= 0.7:
                    continue
                entity_group = r.get("entity_group") or r.get("entity", "MISC")
                word = r.get("word", "").strip()
                if not word:
                    continue
                text_entities.append(
                    Entity(
                        entity=word,
                        type=entity_group,
                        start_char=r.get("start", 0),
                        end_char=r.get("end", 0),
                        confidence=round(float(score), 4),
                    )
                )
            entities_list.append(text_entities)
        return entities_list


def get_ner_extractor() -> NERExtractor:
    global _ner_extractor
    if _ner_extractor is None:
        _ner_extractor = NERExtractor()
    return _ner_extractor
