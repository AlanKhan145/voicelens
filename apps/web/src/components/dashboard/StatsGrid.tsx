import {
  Area,
  AreaChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts";
import type { DashboardStats } from "../../types";

interface StatsGridProps {
  stats: DashboardStats | null | undefined;
  isLoading?: boolean;
}

const metricConfig = [
  {
    key: "sessions",
    label: "Sessions",
    valueKey: "total" as const,
    format: (v: number) => v.toLocaleString(),
  },
  {
    key: "processing_hours",
    label: "Giờ xử lý",
    valueKey: "total" as const,
    format: (v: number) => v.toFixed(1),
  },
  {
    key: "accuracy",
    label: "Chính xác",
    valueKey: "value" as const,
    format: (v: number) => `${v}%`,
  },
  {
    key: "keywords",
    label: "Từ khoá",
    valueKey: "total" as const,
    format: (v: number) => v.toLocaleString(),
  },
] as const;

function MetricCard({
  label,
  value,
  trend,
  sparkline,
}: {
  label: string;
  value: string;
  trend: number;
  sparkline: number[];
}) {
  const trendText =
    trend > 0 ? `↑ +${trend} tuần này` : trend < 0 ? `↓ ${trend} tuần này` : "→ Ổn định";
  const trendColor =
    trend > 0 ? "text-green-600" : trend < 0 ? "text-red-600" : "text-gray-500";

  const data = sparkline.map((v, i) => ({ value: v, index: i }));

  return (
    <div className="rounded-xl border border-gray-100 bg-white p-4 shadow-sm">
      <div className="text-sm font-medium text-gray-500">{label}</div>
      <div className="mt-1 flex items-end justify-between gap-2">
        <span className="text-3xl font-bold text-gray-900">{value}</span>
        <div className="h-10 w-20 shrink-0">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={data} margin={{ top: 2, right: 2, bottom: 2, left: 2 }}>
              <defs>
                <linearGradient id="sparkGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#1E3A8A" stopOpacity={0.3} />
                  <stop offset="100%" stopColor="#1E3A8A" stopOpacity={0} />
                </linearGradient>
              </defs>
              <Tooltip content={() => null} />
              <Area
                type="monotone"
                dataKey="value"
                stroke="#1E3A8A"
                strokeWidth={1}
                fill="url(#sparkGrad)"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>
      <div className={`mt-2 text-xs ${trendColor}`}>{trendText}</div>
    </div>
  );
}

export default function StatsGrid({ stats, isLoading }: StatsGridProps) {
  if (isLoading || !stats) {
    return (
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[1, 2, 3, 4].map((i) => (
          <div
            key={i}
            className="h-28 animate-pulse rounded-xl border border-gray-100 bg-gray-50"
          />
        ))}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {metricConfig.map(({ key, label, valueKey, format }) => {
        const m = stats[key as keyof DashboardStats] as {
          total?: number;
          value?: number;
          trend: number;
          sparkline: number[];
        };
        const val = m?.value ?? m?.total ?? 0;
        return (
          <MetricCard
            key={key}
            label={label}
            value={format(val)}
            trend={m?.trend ?? 0}
            sparkline={m?.sparkline ?? []}
          />
        );
      })}
    </div>
  );
}
