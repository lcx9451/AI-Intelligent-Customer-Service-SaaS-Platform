import { create } from "zustand"

interface UiState {
  sidebarCollapsed: boolean
  toggleSidebar: () => void
  selectedSessionId: string | null
  setSelectedSessionId: (id: string | null) => void
  guideWizardCompleted: boolean
  setGuideWizardCompleted: (completed: boolean) => void
  theme: "light" | "dark"
  setTheme: (theme: "light" | "dark") => void
  language: string
  setLanguage: (lang: string) => void
}

export const useUiStore = create<UiState>()((set) => ({
  sidebarCollapsed: false,
  toggleSidebar: () => set((s) => ({ sidebarCollapsed: !s.sidebarCollapsed })),
  selectedSessionId: null,
  setSelectedSessionId: (id) => set({ selectedSessionId: id }),
  guideWizardCompleted: false,
  setGuideWizardCompleted: (completed) => set({ guideWizardCompleted: completed }),
  theme: "light",
  setTheme: (theme) => set({ theme }),
  language: "zh",
  setLanguage: (language) => set({ language }),
}))
