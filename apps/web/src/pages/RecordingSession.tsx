import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Mic, Square } from "lucide-react";
import { useAudioCapture } from "../hooks/useAudioCapture";
import { WaveformVisualizer } from "../components/recording/WaveformVisualizer";
import { LiveTranscript, type LiveTranscriptSegment } from "../components/recording/LiveTranscript";
import {
  connectToSession,
  disconnectSession,
  getSocket,
} from "../lib/socketClient";
import { createWebSocketStream } from "../lib/webSocketStream";
import { useAuthStore } from "../stores/authStore";
import type { PartialTranscriptEvent } from "../types";

function formatTimestamp(ms: number): string {
  const s = Math.floor(ms / 1000) % 60;
  const m = Math.floor(ms / 60000) % 60;
  const h = Math.floor(ms / 3600000);
  const pad = (n: number) => n.toString().padStart(2, "0");
  return `${pad(h)}:${pad(m)}:${pad(s)}`;
}

function formatDuration(sec: number): string {
  const m = Math.floor(sec / 60);
  const s = sec % 60;
  return `${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`;
}

export default function RecordingSession() {
  const navigate = useNavigate();
  const { accessToken } = useAuthStore();
  const [sessionId, setSessionId] = useState<string>("");
  const [segments, setSegments] = useState<LiveTranscriptSegment[]>([]);
  const [wsStatus, setWsStatus] = useState<"disconnected" | "connecting" | "connected">(
    "disconnected"
  );
  const wsRef = useRef<WebSocket | null>(null);
  const socketRef = useRef<ReturnType<typeof connectToSession> | null>(null);

  const handlePartialTranscript = useCallback((data: PartialTranscriptEvent) => {
    setSegments((prev) => {
      const existing = prev.findIndex(
        (s) => s.id === data.chunk_id && s.is_partial
      );
      if (existing >= 0) {
        const updated = [...prev];
        updated[existing] = { ...updated[existing], text: data.full_text };
        return updated;
      }
      return [
        ...prev,
        {
          id: data.chunk_id,
          speaker_id: data.speaker_id ?? "S1",
          timestamp: data.timestamp_ms
            ? formatTimestamp(data.timestamp_ms)
            : "00:00:00",
          text: data.full_text,
          is_partial: !data.is_final,
        },
      ];
    });
  }, []);

  const onChunk = useCallback(
    (chunk: ArrayBuffer) => {
      const ws = wsRef.current;
      const socket = getSocket();
      if (ws?.readyState === WebSocket.OPEN) {
        ws.send(chunk);
      }
      if (socket?.connected) {
        socket.emit("audio_chunk", chunk);
      }
    },
    []
  );

  const { isRecording, duration, startRecording, stopRecording, streamRef, contextRef } =
    useAudioCapture(onChunk);

  const startSession = useCallback(async () => {
    const sid =
      sessionId ||
      crypto.randomUUID?.() ||
      `sess-${Date.now()}`;
    setSessionId(sid);

    const token = accessToken || "demo-token";

    // Native WebSocket for ingest (audio)
    setWsStatus("connecting");
    const ws = createWebSocketStream(sid, token, {
      onConnected: () => setWsStatus("connected"),
      onClose: () => setWsStatus("disconnected"),
      onError: () => setWsStatus("disconnected"),
    });
    wsRef.current = ws;

    // Socket.io for transcript (if backend supports it)
    try {
      const socket = connectToSession(sid, token);
      socketRef.current = socket;
      socket.on("partial_transcript", handlePartialTranscript);
    } catch {
      // Socket.io server may not be available
    }

    await startRecording();
  }, [accessToken, sessionId, startRecording, handlePartialTranscript]);

  const stopSession = useCallback(() => {
    stopRecording();
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    disconnectSession();
    socketRef.current = null;
    setWsStatus("disconnected");
    if (sessionId) {
      navigate(`/transcript/${sessionId}`);
    }
  }, [stopRecording, sessionId, navigate]);

  useEffect(() => {
    return () => {
      if (isRecording) {
        stopRecording();
      }
      wsRef.current?.close();
      disconnectSession();
    };
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Ghi âm trực tiếp</h1>
        <p className="text-gray-500">
          Bắt đầu ghi âm để chuyển giọng nói thành văn bản theo thời gian thực
        </p>
      </div>

      <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
        <div className="flex items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            {isRecording ? (
              <>
                <div className="flex h-12 w-12 items-center justify-center rounded-full bg-red-100">
                  <span className="h-3 w-3 animate-pulse rounded-full bg-red-500" />
                </div>
                <div>
                  <div className="text-lg font-semibold text-gray-900">
                    {formatDuration(duration)}
                  </div>
                  <div className="text-sm text-gray-500">
                    {wsStatus === "connected"
                      ? "Đã kết nối · Đang ghi"
                      : wsStatus === "connecting"
                      ? "Đang kết nối..."
                      : "Đang ghi..."}
                  </div>
                </div>
              </>
            ) : (
              <div className="flex h-12 w-12 items-center justify-center rounded-full bg-gray-100">
                <Mic className="h-6 w-6 text-gray-600" />
              </div>
            )}
          </div>
          <div className="flex gap-2">
            {isRecording ? (
              <button
                onClick={stopSession}
                className="flex items-center gap-2 rounded-xl bg-red-600 px-6 py-3 font-semibold text-white hover:bg-red-700"
              >
                <Square className="h-5 w-5" />
                Dừng ghi
              </button>
            ) : (
              <button
                onClick={startSession}
                className="flex items-center gap-2 rounded-xl bg-primary px-6 py-3 font-semibold text-white hover:bg-primary/90"
                style={{ backgroundColor: "#1E3A8A" }}
              >
                <Mic className="h-5 w-5" />
                Bắt đầu ghi âm
              </button>
            )}
          </div>
        </div>

        {isRecording && (
          <div className="mt-6">
            <WaveformVisualizer
              audioContext={contextRef.current}
              stream={streamRef.current}
            />
          </div>
        )}
      </div>

      <div>
        <h2 className="mb-3 text-base font-semibold text-gray-900">
          Bản ghi âm trực tiếp
        </h2>
        <LiveTranscript segments={segments} />
      </div>
    </div>
  );
}
