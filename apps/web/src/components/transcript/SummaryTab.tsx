import { AlignLeft, CheckSquare, Zap } from "lucide-react";
import type { SessionSummary } from "../../types";

interface SummaryTabProps {
  summary: SessionSummary;
  onToggleActionItem: (index: number) => void;
}

function Avatar({ name, size = "sm" }: { name: string; size?: "xs" | "sm" }) {
  const sz = size === "xs" ? "h-5 w-5" : "h-6 w-6";
  return (
    <div
      className={`${sz} flex shrink-0 items-center justify-center rounded-full bg-primary/10 text-xs font-medium text-primary`}
    >
      {name.charAt(0)}
    </div>
  );
}

export function SummaryTab({
  summary,
  onToggleActionItem,
}: SummaryTabProps) {
  return (
    <div className="space-y-8">
      <section>
        <div className="mb-2 flex items-center gap-2">
          <AlignLeft className="h-4 w-4 text-gray-500" />
          <h3 className="font-semibold">Overview</h3>
        </div>
        <p className="text-sm leading-relaxed text-gray-700">
          {summary.overview}
        </p>
      </section>

      <section>
        <div className="mb-2 flex items-center gap-2">
          <CheckSquare className="h-4 w-4 text-gray-500" />
          <h3 className="font-semibold">Action items</h3>
        </div>
        <div className="space-y-2">
          {summary.action_items.map((item, i) => (
            <div key={i} className="flex items-start gap-3 py-2">
              <input
                type="checkbox"
                checked={item.completed}
                onChange={() => onToggleActionItem(i)}
                className="mt-1 h-4 w-4 rounded border-gray-300 text-primary focus:ring-primary"
              />
              <span
                className={`flex-1 text-sm text-gray-700 ${
                  item.completed ? "line-through opacity-70" : ""
                }`}
              >
                {item.text}
              </span>
              {item.assignee && <Avatar name={item.assignee} size="xs" />}
            </div>
          ))}
        </div>
        <button className="mt-1 text-sm text-gray-400 hover:text-gray-600">
          + Add an action item
        </button>
      </section>

      <section>
        <div className="mb-2 flex items-center gap-2">
          <Zap className="h-4 w-4 text-gray-500" />
          <h3 className="font-semibold">Insights</h3>
        </div>
        {Object.entries(summary.insights).map(([category, points]) => (
          <div key={category} className="mb-4">
            <h4 className="mb-2 text-sm font-semibold text-gray-900">
              {category}
            </h4>
            <ul className="space-y-1">
              {points.map((point, i) => (
                <li key={i} className="flex gap-2 text-sm text-gray-600">
                  <span className="mt-1 text-gray-400">•</span>
                  {point}
                </li>
              ))}
            </ul>
          </div>
        ))}
      </section>
    </div>
  );
}
