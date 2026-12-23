"use client";

import { createContext, useContext, useMemo } from "react";
import { useAsyncData } from "@/hooks/use-async-data";
import { getSettings, type AppSettings } from "./settings-service";

type AppSettingsContextValue = {
  settings: AppSettings | null;
  aiEnabled: boolean;
  loading: boolean;
  refresh: () => void;
};

const AppSettingsContext = createContext<AppSettingsContextValue | null>(null);

export function AppSettingsProvider({ children }: { children: React.ReactNode }) {
  const { data: settings, loading, reload } = useAsyncData(getSettings);

  const value = useMemo<AppSettingsContextValue>(
    () => ({
      settings,
      aiEnabled: Boolean(settings?.ai_enabled && settings.openai_api_key_set),
      loading,
      refresh: reload,
    }),
    [settings, loading, reload]
  );

  return <AppSettingsContext.Provider value={value}>{children}</AppSettingsContext.Provider>;
}

export function useAppSettings(): AppSettingsContextValue {
  const ctx = useContext(AppSettingsContext);
  if (!ctx) {
    throw new Error("useAppSettings must be used inside AppSettingsProvider");
  }
  return ctx;
}
