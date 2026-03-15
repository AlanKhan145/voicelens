#!/bin/sh
# Create Kafka topics for Voice Lens
# Run after Kafka is healthy

BOOTSTRAP="kafka:29092"
PARTITIONS=12
REPLICATION=1
RETENTION_MS=604800000  # 7 days

topics="audio.raw transcript.partial transcript.complete transcript.diarized nlp.results jobs.upload notifications"

for topic in $topics; do
  echo "Creating topic: $topic"
  kafka-topics --create --if-not-exists \
    --bootstrap-server "$BOOTSTRAP" \
    --partitions "$PARTITIONS" \
    --replication-factor "$REPLICATION" \
    --config retention.ms=$RETENTION_MS \
    --topic "$topic"
done

echo "Topics created successfully"
