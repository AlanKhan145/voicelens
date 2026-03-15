import logging
from confluent_kafka import Consumer

from config import get_settings

logger = logging.getLogger(__name__)


def create_consumer(
    group_id: str, topics: list[str], auto_offset_reset: str = "latest"
) -> Consumer:
    settings = get_settings()
    consumer = Consumer(
        {
            "bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS,
            "group.id": group_id,
            "auto.offset.reset": auto_offset_reset,
            "enable.auto.commit": True,
        }
    )
    consumer.subscribe(topics)
    return consumer
