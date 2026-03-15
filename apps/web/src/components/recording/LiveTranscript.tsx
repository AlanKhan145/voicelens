import { useEffect, useRef, useState } from "react";

export interface LiveTranscriptSegment {
  id: string;
  speaker_id: string;
  timestamp: string;
  text: string;
  is_partial: boolean;
}

const SPEAKER_COLORS: Record<
  string,
  { bg: string; text: string; dot: string }
> = {
  S1: { bg: "bg-blue-100", text: "text-blue-800", dot: "bg-blue-500" },
  S2: { bg: "bg-purple-100", text: "text-purple-800", dot: "bg-purple-500" },
  S3: { bg: "bg-green-100", text: "text-green-800", dot: "bg-green-500" },
  S4: { bg: "bg-orange-100", text: "text-orange-800", dot: "bg-orange-500" },
};

const defaultColors = {
  bg: "bg-gray-100",
  text: "text-gray-800",
  dot: "bg-gray-500",
};

function getColors(speakerId: string) {
  return SPEAKER_COLORS[speakerId] ?? defaultColors;
}

interface LiveTranscriptProps {
  segments: LiveTranscriptSegment[];
}

export function LiveTranscript({ segments }: LiveTranscriptProps) {
  const bottomRef = useRef<HTMLDivElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const [userScrolled, setUserScrolled] = useState(false);

  useEffect(() => {
    if (!userScrolled) {
      bottomRef.current?.scrollIntoView({ behavior: "smooth" });
    }
  }, [segments, userScrolled]);

  const handleScroll = () => {
    const el = containerRef.current;
    if (!el) return;
    const { scrollTop, scrollHeight, clientHeight } = el;
    const isNearBottom = scrollHeight - scrollTop - clientHeight < 80;
    setUserScrolled(!isNearBottom);
  };

  return (
    <div
      ref={containerRef}
      onScroll={handleScroll}
      className="max-h-80 overflow-y-auto rounded-lg border border-gray-200 bg-white"
    >
      {segments.length === 0 ? (
        <div className="p-6 text-center text-sm text-gray-500">
          Bản ghi âm sẽ xuất hiện ở đây khi bạn bắt đầu nói...
        </div>
      ) : (
        segments.map((seg) => {
          const colors = getColors(seg.speaker_id);
          return (
            <div
              key={seg.id}
              className="flex gap-3 border-b border-gray-100 px-4 py-3"
            >
              <span className="mt-1 w-16 shrink-0 text-xs text-gray-400">
                [{seg.timestamp}]
              </span>
              <div className="min-w-0 flex-1">
                <div className="mb-1 flex items-center gap-2">
                  <div
                    className={`h-2 w-2 shrink-0 rounded-full ${colors.dot}`}
                  />
                  <span
                    className={`rounded-full px-2 py-0.5 text-xs font-semibold ${colors.bg} ${colors.text}`}
                  >
                    {seg.speaker_id}
                  </span>
                </div>
                <p
                  className={`text-sm text-gray-800 ${
                    seg.is_partial ? "italic opacity-60" : ""
                  }`}
                >
                  {seg.text}
                  {seg.is_partial && (
                    <span className="ml-1 animate-pulse">▊</span>
                  )}
                </p>
              </div>
            </div>
          );
        })
      )}
      <div ref={bottomRef} />
    </div>
  );
}
