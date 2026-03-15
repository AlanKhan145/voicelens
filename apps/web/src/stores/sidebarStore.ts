import { create } from "zustand";

interface SidebarState {
  isCollapsedDM: boolean;
  isCollapsedFolders: boolean;
  toggleDM: () => void;
  toggleFolders: () => void;
}

export const useSidebarStore = create<SidebarState>((set) => ({
  isCollapsedDM: true,
  isCollapsedFolders: true,
  toggleDM: () => set((state) => ({ isCollapsedDM: !state.isCollapsedDM })),
  toggleFolders: () => set((state) => ({ isCollapsedFolders: !state.isCollapsedFolders })),
}));
