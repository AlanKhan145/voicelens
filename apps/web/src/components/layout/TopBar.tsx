import { ChevronDown, Link2, MoreVertical, Share2 } from "lucide-react";
import { format } from "date-fns";

export interface TopBarProps {
  workspace?: string;
  channel?: string;
  session?: {
    title: string;
    owner: string;
    createdAt: Date;
    duration_s: number;
    participants: { name: string; avatar?: string }[];
  };
  onShare?: () => void;
  onCopyLink?: () => void;
  onMoreOptions?: () => void;
}

function formatDuration(seconds: number): string {
  const mins = Math.floor(seconds / 60);
  return `${mins} min`;
}

export default function TopBar({
  workspace = "Partnerships",
  channel = "Kickoff Meeting",
  session,
  onShare = () => {},
  onCopyLink = () => {},
  onMoreOptions = () => {},
}: TopBarProps) {
  const breadcrumb = [workspace, channel].filter(Boolean).join(" / ");

  return (
    <header className="flex shrink-0 items-center justify-between border-b border-gray-200 bg-white px-6 py-3">
      <div className="min-w-0">
        <div className="text-sm text-gray-500">
          <span>#{breadcrumb}</span>
        </div>
        {session && (
          <>
            <h1 className="mt-0.5 text-lg font-semibold text-gray-900">{session.title}</h1>
            <div className="mt-1 flex flex-wrap items-center gap-2 text-sm text-gray-500">
              <div className="flex -space-x-2">
                {session.participants.slice(0, 3).map((p, i) => (
                  <div
                    key={i}
                    className="flex h-6 w-6 items-center justify-center rounded-full border-2 border-white bg-primary/10 text-xs font-medium text-primary"
                  >
                    {p.avatar ? (
                      <img src={p.avatar} alt="" className="h-full w-full rounded-full object-cover" />
                    ) : (
                      p.name.charAt(0)
                    )}
                  </div>
                ))}
              </div>
              <span>{session.owner}</span>
              <span>·</span>
              <span>{format(session.createdAt, "Today 'at' h:mm a")}</span>
              <span>·</span>
              <span>{formatDuration(session.duration_s)}</span>
              <button className="ml-1 rounded p-0.5 hover:bg-gray-100">
                <ChevronDown className="h-4 w-4" />
              </button>
            </div>
          </>
        )}
      </div>
      <div className="flex shrink-0 items-center gap-2">
        <button
          onClick={onShare}
          className="flex items-center gap-2 rounded-full bg-primary px-4 py-1.5 text-sm font-medium text-white hover:bg-primary/90"
        >
          <Share2 className="h-4 w-4" />
          Share
        </button>
        <button
          onClick={onCopyLink}
          className="rounded-full p-2 text-gray-500 hover:bg-gray-100"
          title="Copy link"
        >
          <Link2 className="h-5 w-5" />
        </button>
        <button
          onClick={onMoreOptions}
          className="rounded-full p-2 text-gray-500 hover:bg-gray-100"
          title="More options"
        >
          <MoreVertical className="h-5 w-5" />
        </button>
      </div>
    </header>
  );
}
