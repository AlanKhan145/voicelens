import { Mic } from "lucide-react";

interface QuickRecordCardProps {
  onRecord: () => void;
}

export default function QuickRecordCard({ onRecord }: QuickRecordCardProps) {
  return (
    <div className="flex flex-col justify-center rounded-xl border border-gray-100 bg-white p-6 shadow-sm">
      <button
        onClick={onRecord}
        className="flex items-center justify-center gap-2 rounded-xl bg-blue-600 px-8 py-4 text-lg font-semibold text-white transition-colors hover:bg-blue-700"
      >
        <Mic className="h-6 w-6" />
        Bắt đầu ghi âm mới
      </button>
    </div>
  );
}
