import { Outlet, useLocation } from "react-router-dom";
import Sidebar from "./Sidebar";
import TopBar from "./TopBar";

const unreadCounts: Record<string, number> = {
  partnerships: 8,
  general: 8,
};

export default function AppLayout() {
  const location = useLocation();

  return (
    <div className="flex h-screen overflow-hidden bg-white">
      <Sidebar currentPath={location.pathname} unreadCounts={unreadCounts} />
      <div className="flex flex-1 flex-col overflow-hidden">
        <TopBar
          workspace="Partnerships"
          channel="Kickoff Meeting"
          session={{
            title: "Kickoff Meeting",
            owner: "Amanda",
            createdAt: new Date(),
            duration_s: 720,
            participants: [{ name: "Amanda" }, { name: "John" }, { name: "Sarah" }],
          }}
          onShare={() => {}}
          onCopyLink={() => {}}
          onMoreOptions={() => {}}
        />
        <main className="flex-1 overflow-y-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
