"use client";

import Link from "next/link";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useAppSettings } from "@/services/settings/app-settings-context";
import { updateSettings, type AppSettings } from "@/services/settings/settings-service";

const DEFAULT_CHAT_MODEL = "gpt-6-luna";
const DEFAULT_TRANSCRIPTION_MODEL = "gpt-transcribe";

export function SettingsForm() {
  const { settings, loading, refresh } = useAppSettings();

  if (settings) {
    return <SettingsFields initialSettings={settings} onSaved={refresh} />;
  }

  if (loading) {
    return (
      <div className="space-y-3">
        <Skeleton className="h-8 w-40" />
        <Skeleton className="h-48 w-full" />
      </div>
    );
  }

  return (
    <div className="rounded-2xl border border-red-500/30 bg-red-500/10 p-6 text-sm">
      <p>Settings konnten nicht geladen werden.</p>
      <Button variant="outline" className="mt-3" onClick={refresh}>
        Erneut versuchen
      </Button>
    </div>
  );
}

function SettingsFields({
  initialSettings,
  onSaved,
}: {
  initialSettings: AppSettings;
  onSaved: () => void;
}) {
  const [settings, setSettings] = useState(initialSettings);
  const [aiEnabled, setAiEnabled] = useState(initialSettings.ai_enabled);
  const [chatModel, setChatModel] = useState(initialSettings.openai_chat_model);
  const [transcriptionModel, setTranscriptionModel] = useState(
    initialSettings.openai_transcription_model
  );
  const [keyDraft, setKeyDraft] = useState("");
  const [saving, setSaving] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  function applySettings(next: AppSettings) {
    setSettings(next);
    setAiEnabled(next.ai_enabled);
    setChatModel(next.openai_chat_model);
    setTranscriptionModel(next.openai_transcription_model);
    setKeyDraft("");
    onSaved();
  }

  async function save() {
    setSaving(true);
    setStatusMessage(null);
    setErrorMessage(null);
    try {
      const body: Parameters<typeof updateSettings>[0] = {
        ai_enabled: aiEnabled,
        openai_chat_model: chatModel || DEFAULT_CHAT_MODEL,
        openai_transcription_model:
          transcriptionModel || DEFAULT_TRANSCRIPTION_MODEL,
      };
      if (keyDraft.trim().length > 0) {
        body.openai_api_key = keyDraft.trim();
      }
      const updated = await updateSettings(body);
      applySettings(updated);
      setStatusMessage("Einstellungen gespeichert.");
    } catch {
      setErrorMessage("Einstellungen konnten nicht gespeichert werden.");
    } finally {
      setSaving(false);
    }
  }

  async function clearKey() {
    setSaving(true);
    setStatusMessage(null);
    setErrorMessage(null);
    try {
      const updated = await updateSettings({ openai_api_key: null });
      applySettings(updated);
      setStatusMessage("OpenAI-Key entfernt.");
    } catch {
      setErrorMessage("Key konnte nicht entfernt werden.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>KI-Einstellungen</CardTitle>
        <CardDescription>
          Aktiviere KI-gestützte Antwortbewertung und Audio-Transkription
          mit deinem eigenen OpenAI-API-Key. Die App funktioniert auch ohne
          KI – heuristische Bewertung bleibt aktiv.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-5">
        <label className="flex items-center justify-between gap-4 rounded-lg border border-white/10 bg-background/40 p-3">
          <span className="text-sm font-medium">KI-Funktionen aktivieren</span>
          <input
            type="checkbox"
            checked={aiEnabled}
            onChange={(event) => setAiEnabled(event.target.checked)}
            className="size-5 cursor-pointer accent-sky-400"
          />
        </label>

        <p className="rounded-lg border border-sky-500/30 bg-sky-500/10 p-3 text-xs text-sky-100">
          Bei aktivierter KI werden Frage, Musterlösung, deine Antworten und
          Sprachaufnahmen an OpenAI übertragen und dort auch außerhalb der EU
          verarbeitet. Gib keine persönlichen Daten in Antworten ein.{" "}
          <Link href="/legal#datenschutz" className="underline">
            Details zum Datenschutz
          </Link>
        </p>

        <div className="space-y-2">
          <label className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
            OpenAI API Key
          </label>
          <div className="flex flex-wrap items-center gap-3">
            <input
              type="password"
              autoComplete="off"
              spellCheck={false}
              value={keyDraft}
              onChange={(event) => setKeyDraft(event.target.value)}
              placeholder={
                settings.openai_api_key_set
                  ? "Gespeichert – neuen Key eingeben um zu ersetzen"
                  : "sk-..."
              }
              className="flex-1 min-w-0 rounded-md border border-white/10 bg-background/40 px-3 py-2 text-sm focus:border-sky-400/50 focus:outline-none"
            />
            {settings.openai_api_key_set ? (
              <Button variant="outline" onClick={clearKey} disabled={saving}>
                Key entfernen
              </Button>
            ) : null}
          </div>
          <p className="text-xs text-muted-foreground">
            {settings.openai_api_key_set
              ? "Ein Key ist gespeichert. Wird nicht erneut angezeigt."
              : "Kein Key gespeichert. Hol dir einen auf platform.openai.com."}
          </p>
        </div>

        <div className="grid gap-3 md:grid-cols-2">
          <div className="space-y-2">
            <label className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
              Chat-Modell
            </label>
            <input
              type="text"
              value={chatModel}
              onChange={(event) => setChatModel(event.target.value)}
              placeholder={DEFAULT_CHAT_MODEL}
              className="w-full rounded-md border border-white/10 bg-background/40 px-3 py-2 text-sm focus:border-sky-400/50 focus:outline-none"
            />
          </div>
          <div className="space-y-2">
            <label className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
              Transkriptions-Modell
            </label>
            <input
              type="text"
              value={transcriptionModel}
              onChange={(event) => setTranscriptionModel(event.target.value)}
              placeholder={DEFAULT_TRANSCRIPTION_MODEL}
              className="w-full rounded-md border border-white/10 bg-background/40 px-3 py-2 text-sm focus:border-sky-400/50 focus:outline-none"
            />
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="text-xs text-muted-foreground" aria-live="polite">
            {errorMessage ? (
              <span className="text-destructive">{errorMessage}</span>
            ) : statusMessage ? (
              <span>{statusMessage}</span>
            ) : null}
          </div>
          <Button onClick={save} disabled={saving}>
            {saving ? "Speichere..." : "Speichern"}
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
