import { create } from "zustand";
import { persist } from "zustand/middleware";

type Theme = "light" | "dark";

export const useThemeStore = create<{
  theme: Theme;
  toggleTheme: () => void;
}>()(
  persist(
    (set) => ({
      theme: "dark",
      toggleTheme: () => set((state) => ({ theme: state.theme === "dark" ? "light" : "dark" }))
    }),
    { name: "career-copilot-theme" }
  )
);

