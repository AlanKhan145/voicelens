/**
 * Native WebSocket client for ingest service audio streaming.
 * Connects to WS /stream/{session_id} with token query param.
 */
const INGEST_WS_URL =
  import.meta.env.VITE_INGEST_WS_URL ??
  import.meta.env.VITE_WS_URL ??
  "ws://localhost:8001";

export type WebSocketStreamStatus = "disconnected" | "connecting" | "connected";

export interface WebSocketStreamCallbacks {
  onConnected?: (sessionId: string) => void;
  onAck?: (chunkId: number) => void;
  onError?: (err: Event) => void;
  onClose?: () => void;
}

export function createWebSocketStream(
  sessionId: string,
  token: string,
  callbacks: WebSocketStreamCallbacks = {}
): WebSocket {
  const url = `${INGEST_WS_URL}/stream/${sessionId}?token=${encodeURIComponent(token)}`;
  const ws = new WebSocket(url);

  ws.binaryType = "arraybuffer";

  ws.onopen = () => {
    // Wait for connected message
  };

  ws.onmessage = (ev) => {
    if (typeof ev.data === "string") {
      try {
        const msg = JSON.parse(ev.data);
        if (msg.type === "connected") {
          callbacks.onConnected?.(msg.session_id ?? sessionId);
        } else if (msg.type === "ack") {
          callbacks.onAck?.(msg.chunk_id);
        }
      } catch {
        // ignore
      }
    }
  };

  ws.onerror = (e) => callbacks.onError?.(e);
  ws.onclose = () => callbacks.onClose?.();

  return ws;
}
