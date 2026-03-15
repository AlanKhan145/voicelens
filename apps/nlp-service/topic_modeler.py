from bertopic import BERTopic

_topic_modeler: BERTopic | None = None


def get_topic_model() -> BERTopic:
    global _topic_modeler
    if _topic_modeler is None:
        _topic_modeler = BERTopic(
            embedding_model="all-MiniLM-L6-v2",
            min_topic_size=2,
            calculate_probabilities=False,
        )
    return _topic_modeler


def extract_topics(segments: list[str]) -> list[str]:
    if not segments or not any(s.strip() for s in segments):
        return []
    docs = [s.strip() for s in segments if s.strip()]
    if len(docs) < 2:
        return []
    try:
        model = get_topic_model()
        topics, _ = model.fit_transform(docs)
        if topics is None:
            return []
        unique = set()
        result: list[str] = []
        for t in topics:
            if t is not None and t >= 0 and t not in unique:
                unique.add(t)
                info = model.get_topic(t)
                if info:
                    top_words = [w for w, _ in info[:3]]
                    result.append("_".join(top_words))
        return result[:10]
    except Exception:
        return []
