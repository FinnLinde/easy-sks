import { apiClient } from "@/services/api/client";
import type { components } from "@/services/api/schema";

export type AppSettings = components["schemas"]["SettingsOut"];
export type AppSettingsUpdate = components["schemas"]["SettingsIn"];

export async function getSettings(): Promise<AppSettings> {
  const { data, error } = await apiClient.GET("/settings");
  if (error || !data) throw new Error("Failed to load settings");
  return data;
}

export async function updateSettings(body: AppSettingsUpdate): Promise<AppSettings> {
  const { data, error } = await apiClient.PUT("/settings", { body });
  if (error || !data) throw new Error("Failed to save settings");
  return data;
}
