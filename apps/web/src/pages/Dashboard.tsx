import { useQuery } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import {
  StatsGrid,
  ActivityChart,
  QuickRecordCard,
  RecentSessions,
  RecentTranscripts,
} from "../components/dashboard";
import { apiClient } from "../lib/api";
import type {
  DashboardStats,
  ActivityDay,
  RecentSession,
  TranscriptExcerpt,
} from "../types";
import { format, subDays } from "date-fns";

// Mock/fallback data when API is unavailable
const fallbackStats: DashboardStats = {
  sessions: {
    total: 142,
    trend: 12,
    sparkline: [20, 24, 22, 28, 25, 30, 32],
  },
  processing_hours: {
    total: 48.5,
    trend: 3,
    sparkline: [6, 7, 6.5, 8, 7, 7.5, 6.5],
  },
  accuracy: {
    value: 94,
    trend: 0,
    sparkline: [93, 94, 94, 94, 94, 94, 94],
  },
  keywords: {
    total: 2847,
    trend: 156,
    sparkline: [380, 420, 390, 410, 430, 405, 412],
  },
};

const fallbackActivity: ActivityDay[] = Array.from({ length: 7 }, (_, i) => {
  const d = subDays(new Date(), 6 - i);
  return {
    date: format(d, "dd/MM/yyyy"),
    minutes: [45, 62, 38, 55, 72, 48, 58][i],
    label: format(d, "EEE"),
  };
});

const fallbackSessions: RecentSession[] = [
  {
    id: "1",
    title: "Team Sync Sprint Review",
    status: "done",
    duration_min: 45,
    createdAt: new Date().toISOString(),
    participant_count: 3,
  },
  {
    id: "2",
    title: "Product Roadmap Q1",
    status: "processing",
    duration_min: 62,
    createdAt: subDays(new Date(), 1).toISOString(),
    participant_count: 5,
  },
  {
    id: "3",
    title: "Design Review - Mobile App",
    status: "done",
    duration_min: 38,
    createdAt: subDays(new Date(), 2).toISOString(),
    participant_count: 4,
  },
  {
    id: "4",
    title: "Customer Feedback Session",
    status: "done",
    duration_min: 55,
    createdAt: subDays(new Date(), 3).toISOString(),
    participant_count: 2,
  },
  {
    id: "5",
    title: "Engineering Standup",
    status: "done",
    duration_min: 28,
    createdAt: subDays(new Date(), 4).toISOString(),
    participant_count: 8,
  },
];

const fallbackTranscript: TranscriptExcerpt[] = [
  {
    speaker_id: "S1",
    speaker_name: "Speaker 1",
    timestamp: "09:01",
    text: "Xin chào mọi người, hôm nay chúng ta sẽ thảo luận về tiến độ sprint và các task cần hoàn thành trong tuần tới.",
  },
  {
    speaker_id: "S2",
    speaker_name: "Speaker 2",
    timestamp: "09:02",
    text: "Tôi đã hoàn thành task FE-234, đang chờ review từ team lead. Phần backend cũng đã integrate xong.",
  },
];

interface DashboardApiResponse {
  stats?: DashboardStats;
  activity?: ActivityDay[];
  recent_sessions?: RecentSession[];
  recent_transcript?: TranscriptExcerpt[];
}

export default function Dashboard() {
  const navigate = useNavigate();

  const { data, isLoading } = useQuery({
    queryKey: ["dashboard-stats"],
    queryFn: async () => {
      try {
        return await apiClient.get<DashboardApiResponse>("/api/dashboard/stats");
      } catch {
        return {};
      }
    },
    staleTime: 60_000,
    retry: 1,
  });

  const stats = data?.stats ?? fallbackStats;
  const activityData = data?.activity ?? fallbackActivity;
  const recentSessions = data?.recent_sessions ?? fallbackSessions;
  const latestTranscript = data?.recent_transcript ?? fallbackTranscript;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">
          Dashboard – Voice Lens
        </h1>
        <p className="text-gray-500">Tổng quan hoạt động của bạn</p>
      </div>

      <StatsGrid stats={stats} isLoading={isLoading} />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <ActivityChart data={activityData} />
        </div>
        <div>
          <QuickRecordCard onRecord={() => navigate("/recording")} />
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <RecentSessions sessions={recentSessions} />
        <RecentTranscripts transcript={latestTranscript} />
      </div>
    </div>
  );
}
