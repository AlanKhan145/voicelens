import { useState, useCallback, useEffect } from "react";
import { useParams, useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../lib/api";
import {
  SummaryTab,
  TranscriptTab,
  AudioPlayerBar,
  ExportPanel,
} from "../components/transcript";
import type {
  SessionSummary,
  TranscriptViewSegment,
} from "../types";
import { clsx } from "clsx";

interface SessionDetail {
  id: string;
  title: string;
  summary?: SessionSummary;
  segments?: TranscriptViewSegment[];
  audio_url?: string;
  status?: string;
}

const fallbackSummary: SessionSummary = {
  overview:
    "Cuộc họp sprint review diễn ra với sự tham gia của 3 thành viên. Team đã hoàn thành 85% các task trong sprint này. Các vấn đề về tích hợp API đã được giải quyết. Sprint tiếp theo sẽ tập trung vào cải thiện hiệu suất và triển khai tính năng tìm kiếm.",
  action_items: [
    { text: "Hoàn thiện tài liệu API cho module Search", completed: false, assignee: "Minh" },
    { text: "Review PR #234 - Diarization pipeline", completed: true, assignee: "Lan" },
    { text: "Cập nhật dashboard với metrics mới", completed: false },
  ],
  insights: {
    "Công nghệ": [
      "Sử dụng Elasticsearch cho full-text search",
      "Whisper large-v3 cho ASR chính xác hơn",
    ],
    "Tiến độ": [
      "Sprint velocity tăng 12% so với sprint trước",
      "3 bugs critical đã được fix",
    ],
  },
};

const fallbackSegments: TranscriptViewSegment[] = [
  { id: "1", speaker_id: "S1", speaker_name: "Nguyễn Văn A", start_ms: 0, text: "Xin chào mọi người, bắt đầu cuộc họp sprint review hôm nay.", keywords: ["sprint", "review"] },
  { id: "2", speaker_id: "S2", speaker_name: "Trần Thị B", start_ms: 15000, text: "Tôi đã hoàn thành task FE-234 và FE-235. Đang chờ code review.", keywords: ["task", "code review"] },
  { id: "3", speaker_id: "S1", speaker_name: "Nguyễn Văn A", start_ms: 35000, text: "Cảm ơn. Team backend có báo cáo gì không?", keywords: ["backend"] },
  { id: "4", speaker_id: "S3", speaker_name: "Lê Văn C", start_ms: 45000, text: "API search đã xong, đang test tích hợp với frontend.", keywords: ["API", "search"] },
  { id: "5", speaker_id: "S2", speaker_name: "Trần Thị B", start_ms: 60000, text: "Về phần diarization, mô hình mới cho độ chính xác cao hơn khoảng 5%.", keywords: ["diarization"] },
];

export default function TranscriptViewer() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const [activeTab, setActiveTab] = useState<"summary" | "transcript">("summary");
  const [actionItems, setActionItems] = useState(fallbackSummary.action_items);

  const { data } = useQuery({
    queryKey: ["session", sessionId],
    queryFn: async () => {
      try {
        return await apiClient.get<SessionDetail>(`/api/sessions/${sessionId}`);
      } catch {
        return {};
      }
    },
    enabled: !!sessionId,
  });

  const summary = data?.summary ?? fallbackSummary;
  const segments = data?.segments ?? fallbackSegments;
  const audioUrl = data?.audio_url ?? null;

  const toggleActionItem = useCallback((index: number) => {
    setActionItems((prev) => {
      const next = [...prev];
      next[index] = { ...next[index], completed: !next[index].completed };
      return next;
    });
  }, []);

  const displaySummary: SessionSummary = {
    ...summary,
    action_items: actionItems,
  };

  return (
    <div className="flex flex-col pb-24">
      <div className="mb-6 flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            {data?.title ?? "Team Sync Sprint Review"}
          </h1>
          <p className="text-gray-500">
            Session {sessionId}
          </p>
        </div>
        <ExportPanel sessionId={sessionId ?? ""} />
      </div>

      <div className="mb-6 flex gap-2 border-b border-gray-200">
        <button
          onClick={() => setActiveTab("summary")}
          className={clsx(
            "border-b-2 px-4 py-2 text-sm font-medium transition-colors",
            activeTab === "summary"
              ? "border-primary text-primary"
              : "border-transparent text-gray-500 hover:text-gray-700"
          )}
          style={
            activeTab === "summary"
              ? { borderColor: "#1E3A8A", color: "#1E3A8A" }
              : undefined
          }
        >
          Summary
        </button>
        <button
          onClick={() => setActiveTab("transcript")}
          className={clsx(
            "border-b-2 px-4 py-2 text-sm font-medium transition-colors",
            activeTab === "transcript"
              ? "border-primary text-primary"
              : "border-transparent text-gray-500 hover:text-gray-700"
          )}
          style={
            activeTab === "transcript"
              ? { borderColor: "#1E3A8A", color: "#1E3A8A" }
              : undefined
          }
        >
          Transcript
        </button>
      </div>

      <div className="flex-1">
        {activeTab === "summary" ? (
          <SummaryTab
            summary={displaySummary}
            onToggleActionItem={toggleActionItem}
          />
        ) : (
          <TranscriptTab
            segments={segments}
            onSeek={(timeSec) => {
              const audio = document.querySelector("audio");
              if (audio) {
                audio.currentTime = timeSec;
                audio.play();
              }
            }}
          />
        )}
      </div>

      <AudioPlayerBar
        audioUrl={audioUrl}
        initialSeekSec={initialSeekSec}
        onSeek={(t) => {
          const audio = document.querySelector("audio");
          if (audio) audio.currentTime = t;
        }}
      />
    </div>
  );
}
