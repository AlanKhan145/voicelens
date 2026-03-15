import { useState } from "react";
import type { TranscriptViewSegment } from "../../types";

interface TranscriptTabProps {
  segments: TranscriptViewSegment[];
  onSeek: (timeSec: number) => void;
}

function formatTimestamp(ms: number): string {
  const s = Math.floor(ms / 1000) % 60;
  const m = Math.floor(ms / 60000) % 60;
  const h = Math.floor(ms / 3600000);
  const pad = (n: number) => n.toString().padStart(2, "0");
  return h > 0 ? `${pad(h)}:${pad(m)}:${pad(s)}` : `${pad(m)}:${pad(s)}`;
}

function highlightKeywords(text: string, keywords?: string[]): string {
  if (!keywords?.length) return text;
  let result = text;
  keywords.forEach((kw) => {
    const re = new RegExp(`(${kw.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")})`, "gi");
    result = result.replace(re, "<mark class='bg-yellow-200 rounded px-0.5'>$1</mark>");
  });
  return result;
}

function Avatar({ name, size = "sm" }: { name: string; size?: "sm" }) {
  return (
    <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary/10 text-sm font-medium text-primary">
      {name.charAt(0)}
    </div>
  );
}

export function TranscriptTab({
  segments,
  onSeek,
}: TranscriptTabProps) {
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editedText, setEditedText] = useState<Record<string, string>>({});

  const handleSaveEdit = (id: string, value: string) => {
    setEditedText((prev) => ({ ...prev, [id]: value }));
    setEditingId(null);
  };

  return (
    <div className="space-y-1">
      {segments.map((seg) => {
        const text = editedText[seg.id] ?? seg.text;
        const isEditing = editingId === seg.id;
        return (
          <div
            key={seg.id}
            className="flex cursor-pointer gap-3 rounded-lg border-b border-gray-50 px-2 py-3 hover:bg-gray-50"
            onClick={(e) => {
              if (!isEditing) {
                onSeek(seg.start_ms / 1000);
              }
            }}
          >
            <Avatar name={seg.speaker_name || seg.speaker_id} />
            <div className="min-w-0 flex-1">
              <div className="mb-0.5 flex items-center gap-2">
                <span className="text-sm font-semibold text-gray-900">
                  {seg.speaker_name || seg.speaker_id}
                </span>
                <span className="text-xs text-gray-400">
                  {formatTimestamp(seg.start_ms)}
                </span>
              </div>
              {isEditing ? (
                <textarea
                  className="w-full resize-none rounded border border-gray-200 p-2 text-sm"
                  defaultValue={text}
                  onBlur={(e) => handleSaveEdit(seg.id, e.target.value)}
                  onClick={(e) => e.stopPropagation()}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" && !e.shiftKey) {
                      (e.target as HTMLTextAreaElement).blur();
                    }
                  }}
                  autoFocus
                  rows={3}
                />
              ) : (
                <p
                  className="text-sm leading-relaxed text-gray-700"
                  dangerouslySetInnerHTML={{
                    __html: highlightKeywords(text, seg.keywords),
                  }}
                  onDoubleClick={(e) => {
                    e.preventDefault();
                    setEditingId(seg.id);
                  }}
                />
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}
