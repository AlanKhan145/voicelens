import { useRef, useState, useEffect } from "react";
import {
  Play,
  Pause,
  Square,
  Mic,
  MessageSquare,
  CheckSquare,
  Image,
} from "lucide-react";

function formatTime(sec: number): string {
  const m = Math.floor(sec / 60);
  const s = Math.floor(sec % 60);
  return `${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`;
}

interface AudioPlayerBarProps {
  audioUrl: string | null;
  initialSeekSec?: number;
  onSeek?: (timeSec: number) => void;
}

const SPEEDS = [0.75, 1, 1.25, 1.5, 2];

export function AudioPlayerBar({
  audioUrl,
  initialSeekSec,
  onSeek,
}: AudioPlayerBarProps) {
  const audioRef = useRef<HTMLAudioElement>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [speed, setSpeed] = useState(1);

  useEffect(() => {
    const audio = audioRef.current;
    if (!audio) return;
    const onTimeUpdate = () => setCurrentTime(audio.currentTime);
    const onLoadedMetadata = () => setDuration(audio.duration);
    const onEnded = () => setIsPlaying(false);
    const onCanPlay = () => {
      if (initialSeekSec != null && initialSeekSec > 0) {
        audio.currentTime = initialSeekSec;
        setCurrentTime(initialSeekSec);
      }
    };
    audio.addEventListener("timeupdate", onTimeUpdate);
    audio.addEventListener("loadedmetadata", onLoadedMetadata);
    audio.addEventListener("ended", onEnded);
    audio.addEventListener("canplay", onCanPlay);
    return () => {
      audio.removeEventListener("timeupdate", onTimeUpdate);
      audio.removeEventListener("loadedmetadata", onLoadedMetadata);
      audio.removeEventListener("ended", onEnded);
      audio.removeEventListener("canplay", onCanPlay);
    };
  }, [audioUrl, initialSeekSec]);

  useEffect(() => {
    const audio = audioRef.current;
    if (audio) audio.playbackRate = speed;
  }, [speed]);

  const togglePlay = () => {
    const audio = audioRef.current;
    if (!audio) return;
    if (isPlaying) {
      audio.pause();
    } else {
      audio.play();
    }
    setIsPlaying(!isPlaying);
  };

  const handleStop = () => {
    const audio = audioRef.current;
    if (audio) {
      audio.pause();
      audio.currentTime = 0;
      setIsPlaying(false);
      setCurrentTime(0);
    }
  };

  const handleSeek = (e: React.ChangeEvent<HTMLInputElement>) => {
    const t = parseFloat(e.target.value);
    const audio = audioRef.current;
    if (audio) {
      audio.currentTime = t;
      setCurrentTime(t);
      onSeek?.(t);
    }
  };

  if (!audioUrl) {
    return (
      <div className="sticky bottom-0 flex items-center justify-center gap-4 border-t border-gray-200 bg-white px-6 py-4">
        <p className="text-sm text-gray-500">Không có file âm thanh</p>
      </div>
    );
  }

  return (
    <div className="sticky bottom-0 flex flex-col gap-2 border-t border-gray-200 bg-white px-6 py-4">
      <audio ref={audioRef} src={audioUrl} preload="metadata" />
      <div className="flex items-center gap-4">
        <button
          onClick={togglePlay}
          className="flex h-10 w-10 items-center justify-center rounded-full bg-primary text-white hover:bg-primary/90"
          style={{ backgroundColor: "#1E3A8A" }}
        >
          {isPlaying ? (
            <Pause className="h-5 w-5" />
          ) : (
            <Play className="ml-0.5 h-5 w-5" />
          )}
        </button>
        <button
          onClick={handleStop}
          className="flex h-10 w-10 items-center justify-center rounded-full bg-gray-200 text-gray-700 hover:bg-gray-300"
        >
          <Square className="h-4 w-4" />
        </button>
        <div className="flex-1">
          <input
            type="range"
            min={0}
            max={duration || 100}
            value={currentTime}
            onChange={handleSeek}
            className="w-full accent-primary"
          />
        </div>
        <span className="w-12 text-right text-sm text-gray-500">
          {formatTime(currentTime)}
        </span>
      </div>
      <div className="flex items-center justify-between">
        <div className="flex gap-2">
          <button className="rounded p-2 text-gray-500 hover:bg-gray-100" title="Chapters">
            <Mic className="h-4 w-4" />
          </button>
          <button className="rounded p-2 text-gray-500 hover:bg-gray-100" title="Comments">
            <MessageSquare className="h-4 w-4" />
          </button>
          <button className="rounded p-2 text-gray-500 hover:bg-gray-100" title="Action items">
            <CheckSquare className="h-4 w-4" />
          </button>
          <button className="rounded p-2 text-gray-500 hover:bg-gray-100" title="Screenshots">
            <Image className="h-4 w-4" />
          </button>
        </div>
        <div className="flex gap-1">
          {SPEEDS.map((s) => (
            <button
              key={s}
              onClick={() => setSpeed(s)}
              className={`rounded px-2 py-1 text-xs font-medium ${
                speed === s
                  ? "bg-primary text-white"
                  : "bg-gray-100 text-gray-600 hover:bg-gray-200"
              }`}
              style={speed === s ? { backgroundColor: "#1E3A8A" } : undefined}
            >
              {s}x
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
