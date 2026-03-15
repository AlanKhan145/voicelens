import { useState } from "react";
import { NavLink } from "react-router-dom";
import {
  Home,
  Bot,
  Search,
  Grid3X3,
  Lock,
  ChevronDown,
  ChevronRight,
  UserCircle,
  Mic,
  UserPlus,
} from "lucide-react";
import { clsx } from "clsx";
import { useSidebarStore } from "../../stores/sidebarStore";

const navItems = [
  { icon: Home, label: "Home", path: "/" },
  { icon: Bot, label: "AI Chat", path: "/chat" },
  { icon: Search, label: "Search", path: "/search" },
  { icon: Grid3X3, label: "Apps", path: "/apps" },
];

const channels = [
  { id: "partnerships", name: "Partnerships", type: "public" as const, unread: 8 },
  { id: "design-team", name: "Design Team", type: "private" as const, unread: 0 },
  { id: "general", name: "General", type: "public" as const, unread: 8 },
  { id: "collaborations", name: "Collaborations", type: "private" as const, unread: 0 },
];

const suggestedChannels = [
  { id: "sales", name: "Sales" },
  { id: "marketing", name: "Marketing Team" },
  { id: "user-testing", name: "User Testing" },
];

export interface SidebarProps {
  currentPath: string;
  unreadCounts?: Record<string, number>;
}

export default function Sidebar({ currentPath, unreadCounts = {} }: SidebarProps) {
  const [channelsExpanded, setChannelsExpanded] = useState(true);
  const { isCollapsedDM, isCollapsedFolders, toggleDM, toggleFolders } = useSidebarStore();

  return (
    <aside className="flex w-[240px] flex-col border-r border-gray-200 bg-white">
      {/* Logo */}
      <div className="flex items-center gap-2 px-4 py-4">
        <Mic className="h-6 w-6 text-primary" />
        <span className="text-lg font-bold text-primary">Voice Lens</span>
      </div>

      {/* User section */}
      <div className="border-t border-gray-100 px-3 py-3">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2 overflow-hidden">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary/10">
              <UserCircle className="h-5 w-5 text-primary" />
            </div>
            <div className="min-w-0">
              <div className="truncate text-sm font-medium text-gray-900">Amanda</div>
              <div className="truncate text-xs text-gray-500">Acme Corp</div>
            </div>
          </div>
          <ChevronDown className="h-4 w-4 shrink-0 text-gray-400" />
        </div>
        <button className="mt-2 flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-gray-600 hover:bg-gray-100">
          <UserPlus className="h-4 w-4" />
          + Invite Teammates
        </button>
      </div>

      {/* Nav items */}
      <nav className="space-y-0.5 px-3 py-2">
        {navItems.map(({ icon: Icon, label, path }) => (
          <NavLink
            key={path}
            to={path}
            className={({ isActive }) =>
              clsx(
                "flex items-center gap-3 rounded-lg px-3 py-2 text-sm",
                isActive
                  ? "bg-blue-100 font-medium text-blue-700"
                  : "text-gray-700 hover:bg-gray-100"
              )
            }
          >
            <Icon className="h-5 w-5 shrink-0" />
            {label}
          </NavLink>
        ))}
      </nav>

      {/* Channels */}
      <div className="mt-2 flex-1 overflow-y-auto px-3">
        <button
          onClick={() => setChannelsExpanded(!channelsExpanded)}
          className="flex w-full items-center gap-1 py-1 text-xs font-semibold uppercase tracking-wider text-gray-500"
        >
          {channelsExpanded ? (
            <ChevronDown className="h-3.5 w-3.5" />
          ) : (
            <ChevronRight className="h-3.5 w-3.5" />
          )}
          CHANNELS
        </button>
        {channelsExpanded && (
          <div className="mt-1 space-y-0.5">
            {channels.map((ch) => {
              const unread = unreadCounts[ch.id] ?? ch.unread;
              return (
                <div
                  key={ch.id}
                  className={clsx(
                    "flex items-center justify-between gap-2 rounded-lg px-3 py-2 text-sm",
                    currentPath.includes(ch.id)
                      ? "bg-blue-100 font-medium text-blue-700"
                      : "text-gray-700 hover:bg-gray-100"
                  )}
                >
                  <div className="flex min-w-0 items-center gap-2">
                    <span className="flex shrink-0 text-base">
                      {ch.type === "public" ? "#" : <Lock className="h-3.5 w-3.5 text-gray-400" />}
                    </span>
                    <span className={clsx("truncate", ch.type === "private" && "text-gray-500")}>
                      {ch.name}
                    </span>
                  </div>
                  {unread > 0 && (
                    <span className="shrink-0 rounded-full bg-blue-600 px-1.5 py-0.5 text-xs font-medium text-white min-w-[1.25rem] text-center">
                      {unread}
                    </span>
                  )}
                </div>
              );
            })}
          </div>
        )}

        {/* Suggested */}
        {channelsExpanded && (
          <div className="mt-4">
            <div className="mb-1 text-xs font-semibold text-gray-500">Suggested</div>
            <div className="space-y-0.5">
              {suggestedChannels.map((ch) => (
                <div
                  key={ch.id}
                  className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm text-gray-600 hover:bg-gray-100"
                >
                  <span>#</span>
                  <span className="truncate">{ch.name}</span>
                </div>
              ))}
            </div>
            <button className="mt-1 w-full rounded-lg px-3 py-1.5 text-left text-sm text-gray-500 hover:bg-gray-100">
              View All Suggested (3)
            </button>
          </div>
        )}

        {/* DIRECT MESSAGES */}
        <button
          onClick={toggleDM}
          className="mt-4 flex w-full items-center gap-1 py-1 text-xs font-semibold uppercase tracking-wider text-gray-500"
        >
          {isCollapsedDM ? (
            <ChevronRight className="h-3.5 w-3.5" />
          ) : (
            <ChevronDown className="h-3.5 w-3.5" />
          )}
          DIRECT MESSAGES
        </button>

        {/* FOLDERS */}
        <button
          onClick={toggleFolders}
          className="mt-2 flex w-full items-center gap-1 py-1 text-xs font-semibold uppercase tracking-wider text-gray-500"
        >
          {isCollapsedFolders ? (
            <ChevronRight className="h-3.5 w-3.5" />
          ) : (
            <ChevronDown className="h-3.5 w-3.5" />
          )}
          FOLDERS
        </button>
      </div>

      {/* Plan bar */}
      <div className="mt-auto border-t border-gray-200 px-4 py-3">
        <div className="flex items-center justify-between gap-2">
          <span className="text-sm font-medium text-gray-700">Basic</span>
          <div className="h-1.5 flex-1 rounded-full bg-gradient-to-r from-gray-200 to-primary/30" />
          <button className="shrink-0 rounded-full bg-primary px-4 py-1.5 text-sm font-medium text-white hover:bg-primary/90">
            Upgrade
          </button>
        </div>
      </div>
    </aside>
  );
}
