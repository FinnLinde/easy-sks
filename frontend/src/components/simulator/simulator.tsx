"use client";

import { useState, type ReactNode } from "react";
import { CheckCircle2, Loader2, XCircle, type LucideIcon } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { SessionTimer } from "./session-timer";
import {
  useSimulator,
  type SimulatorApi,
  type SimulatorHistoryItem,
  type SimulatorQuestion,
  type SimulatorResult,
  type SimulatorSession,
  type SimulatorTemplate,
} from "./use-simulator";

export type AnswerInputProps = {
  value: string;
  onChange: (value: string) => void;
  disabled: boolean;
};

export type SimulatorConfig<T, Q, R> = {
  api: SimulatorApi<T, Q, R>;
  title: string;
  subtitle: string;
  startTitle: string;
  sheetLabel: string;
  sheetName: string;
  historyTitle: string;
  historyEmpty: string;
  questionLabel: string;
  submitLabel: string;
  resultIcon: LucideIcon;
  templateSize: (template: T) => string;
  facts: (template: T) => [label: string, value: string][];
  canStart: (template: T) => boolean;
  setupNotice?: (template: T) => ReactNode;
  questionNumber: (question: Q) => number;
  questionBadge?: (question: Q) => ReactNode;
  renderQuestion: (question: Q) => ReactNode;
  renderAnswerInput: (props: AnswerInputProps) => ReactNode;
  renderResultQuestions: (result: R) => ReactNode;
};

export function Simulator<
  T extends SimulatorTemplate,
  Q extends SimulatorQuestion,
  R extends SimulatorResult,
>({ config }: { config: SimulatorConfig<T, Q, R> }) {
  const simulator = useSimulator(config.api);
  const { setup, session, result, pending } = simulator;

  return (
    <div className="mx-auto w-full max-w-7xl space-y-6 px-4 py-6 md:px-6 md:py-8">
      <div className="space-y-2">
        <h1 className="text-2xl font-semibold tracking-tight md:text-3xl">{config.title}</h1>
        <p className="text-sm text-muted-foreground">{config.subtitle}</p>
      </div>

      {simulator.error ? (
        <Card className="border-red-500/30 bg-red-500/10">
          <CardContent className="p-4 text-sm text-red-200">{simulator.error}</CardContent>
        </Card>
      ) : null}

      {result ? (
        <ResultView config={config} result={result} onClose={simulator.closeResult} />
      ) : session ? (
        <ActiveSession
          config={config}
          session={session}
          currentIndex={simulator.currentIndex}
          answers={simulator.answers}
          dirtyIds={simulator.dirtyIds}
          saving={pending === "save"}
          submitting={pending === "submit"}
          onAnswerChange={simulator.changeAnswer}
          onNavigate={simulator.goTo}
          onSubmit={simulator.submit}
        />
      ) : (
        <div className="grid gap-6 lg:grid-cols-[1.2fr_1fr]">
          <StartCard
            config={config}
            templates={setup.data?.templates ?? []}
            loading={setup.loading}
            starting={pending === "start"}
            onStart={simulator.start}
          />
          <HistoryCard
            config={config}
            history={setup.data?.history ?? []}
            loadingResult={pending === "result"}
            onOpenResult={simulator.openResult}
          />
        </div>
      )}
    </div>
  );
}

function StartCard<T extends SimulatorTemplate, Q, R>({
  config,
  templates,
  loading,
  starting,
  onStart,
}: {
  config: SimulatorConfig<T, Q, R>;
  templates: T[];
  loading: boolean;
  starting: boolean;
  onStart: (sheetNumber: number) => void;
}) {
  const [chosenSheet, setChosenSheet] = useState<number | null>(null);
  const selected =
    templates.find((template) => template.sheet_number === chosenSheet) ??
    templates.find(config.canStart) ??
    templates[0];

  return (
    <Card className="border-white/10 bg-card/70">
      <CardHeader>
        <CardTitle>{config.startTitle}</CardTitle>
      </CardHeader>
      <CardContent className="space-y-5">
        {loading ? (
          <BusyLabel className="text-sm text-muted-foreground">Lade Aufgaben...</BusyLabel>
        ) : selected ? (
          <>
            <label className="flex flex-col gap-2 text-sm">
              <span className="text-muted-foreground">{config.sheetLabel}</span>
              <select
                value={selected.sheet_number}
                onChange={(event) => setChosenSheet(Number(event.target.value))}
                className="rounded-lg border border-white/15 bg-background/40 px-3 py-2"
              >
                {templates.map((template) => (
                  <option key={template.sheet_number} value={template.sheet_number}>
                    {template.display_name} ({config.templateSize(template)})
                  </option>
                ))}
              </select>
            </label>

            <div className="space-y-2 rounded-lg border border-white/10 bg-background/40 p-4 text-sm">
              {config.facts(selected).map(([label, value]) => (
                <div key={label} className="flex items-center justify-between gap-3">
                  <span className="text-muted-foreground">{label}</span>
                  <span className="font-medium">{value}</span>
                </div>
              ))}
            </div>

            {config.setupNotice?.(selected)}

            <Button
              onClick={() => onStart(selected.sheet_number)}
              disabled={starting || !config.canStart(selected)}
              className="w-full"
              size="lg"
            >
              {starting ? <BusyLabel>Starte...</BusyLabel> : "Simulation starten"}
            </Button>
          </>
        ) : null}
      </CardContent>
    </Card>
  );
}

function HistoryCard<T, Q, R>({
  config,
  history,
  loadingResult,
  onOpenResult,
}: {
  config: SimulatorConfig<T, Q, R>;
  history: SimulatorHistoryItem[];
  loadingResult: boolean;
  onOpenResult: (sessionId: string) => void;
}) {
  return (
    <Card className="border-white/10 bg-card/70">
      <CardHeader>
        <CardTitle>{config.historyTitle}</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        {!history.length ? (
          <p className="text-sm text-muted-foreground">{config.historyEmpty}</p>
        ) : (
          history.map((item) => (
            <div
              key={item.session_id}
              className="rounded-lg border border-white/10 bg-background/40 p-3"
            >
              <div className="flex items-start justify-between gap-2">
                <div>
                  <p className="text-sm font-medium">
                    {config.sheetName} {item.sheet_number}
                  </p>
                  <p className="text-xs text-muted-foreground">
                    {new Date(item.started_at).toLocaleString("de-DE")}
                  </p>
                </div>
                <span
                  className={`rounded-full px-2 py-0.5 text-xs ${
                    item.passed
                      ? "bg-emerald-500/20 text-emerald-200"
                      : "bg-red-500/20 text-red-200"
                  }`}
                >
                  {item.passed ? "Bestanden" : "Nicht bestanden"}
                </span>
              </div>

              <div className="mt-2 flex items-center justify-between text-xs text-muted-foreground">
                <span>
                  Punkte: {item.total_score ?? "-"} / {item.max_score ?? "-"}
                </span>
                {item.time_over ? <span>Zeit abgelaufen</span> : null}
              </div>

              <Button
                size="sm"
                variant="outline"
                className="mt-3 w-full"
                onClick={() => onOpenResult(item.session_id)}
                disabled={loadingResult}
              >
                {loadingResult ? "Lade..." : "Ergebnis ansehen"}
              </Button>
            </div>
          ))
        )}
      </CardContent>
    </Card>
  );
}

function ActiveSession<T, Q, R>({
  config,
  session,
  currentIndex,
  answers,
  dirtyIds,
  saving,
  submitting,
  onAnswerChange,
  onNavigate,
  onSubmit,
}: {
  config: SimulatorConfig<T, Q, R>;
  session: SimulatorSession<Q>;
  currentIndex: number;
  answers: Record<string, string>;
  dirtyIds: ReadonlySet<string>;
  saving: boolean;
  submitting: boolean;
  onAnswerChange: (questionId: string, value: string) => void;
  onNavigate: (index: number) => void;
  onSubmit: () => void;
}) {
  const question = session.questions[currentIndex];
  const questionId = config.api.questionId(question);
  const lastIndex = session.questions.length - 1;
  const busy = saving || submitting;

  return (
    <div className="grid gap-6 lg:grid-cols-[280px_1fr]">
      <Card className="border-white/10 bg-card/70">
        <CardHeader>
          <CardTitle className="text-base">
            {config.sheetName} {session.sheet_number}
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <SessionTimer deadlineAt={session.deadline_at} timeOver={session.time_over} />

          <div className="grid grid-cols-5 gap-2">
            {session.questions.map((item, index) => {
              const id = config.api.questionId(item);
              const hasAnswer = Boolean((answers[id] ?? "").trim());
              return (
                <button
                  key={id}
                  type="button"
                  className={`rounded-md border px-0 py-2 text-xs transition-colors ${
                    index === currentIndex
                      ? "border-sky-400 bg-sky-500/20 text-sky-100"
                      : hasAnswer
                        ? "border-emerald-500/40 bg-emerald-500/15 text-emerald-100"
                        : "border-white/10 bg-background/40 text-muted-foreground hover:text-foreground"
                  }`}
                  onClick={() => onNavigate(index)}
                  disabled={busy}
                >
                  {config.questionNumber(item)}
                </button>
              );
            })}
          </div>
        </CardContent>
      </Card>

      <Card className="border-white/10 bg-card/70">
        <CardHeader>
          <div className="flex items-center justify-between gap-3">
            <CardTitle className="text-base">
              {config.questionLabel} {config.questionNumber(question)} von{" "}
              {session.questions.length}
            </CardTitle>
            {config.questionBadge?.(question)}
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          {config.renderQuestion(question)}

          <div key={questionId}>
            {config.renderAnswerInput({
              value: answers[questionId] ?? "",
              onChange: (value) => onAnswerChange(questionId, value),
              disabled: busy,
            })}
          </div>

          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="text-xs text-muted-foreground">
              {saving
                ? "Speichere..."
                : dirtyIds.has(questionId)
                  ? "Nicht gespeichert"
                  : "Gespeichert"}
            </div>
            <div className="flex items-center gap-2">
              <Button
                variant="outline"
                onClick={() => onNavigate(currentIndex - 1)}
                disabled={currentIndex === 0 || busy}
              >
                Zurück
              </Button>
              <Button
                variant="outline"
                onClick={() => onNavigate(currentIndex + 1)}
                disabled={currentIndex >= lastIndex || busy}
              >
                Weiter
              </Button>
              <Button onClick={onSubmit} disabled={busy}>
                {submitting ? <BusyLabel>Abgabe...</BusyLabel> : config.submitLabel}
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

function ResultView<T, Q, R extends SimulatorResult>({
  config,
  result,
  onClose,
}: {
  config: SimulatorConfig<T, Q, R>;
  result: R;
  onClose: () => void;
}) {
  const Icon = config.resultIcon;

  return (
    <Card className="border-white/10 bg-card/70">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-lg">
          <Icon className="size-5" />
          Ergebnis {config.sheetName} {result.sheet_number}
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid gap-3 md:grid-cols-4">
          <ResultKpi label="Punktzahl" value={`${result.total_score} / ${result.max_score}`} />
          <ResultKpi label="Bestehen" value={`${result.pass_score_threshold} Punkte`} />
          <ResultKpi
            label="Status"
            value={result.passed ? "Bestanden" : "Nicht bestanden"}
            accentClass={result.passed ? "text-emerald-200" : "text-red-200"}
          />
          <ResultKpi
            label="Zeitlimit"
            value={result.time_over ? "Überschritten" : "Eingehalten"}
            accentClass={result.time_over ? "text-red-200" : "text-emerald-200"}
          />
        </div>

        {result.time_over ? (
          <div className="rounded-lg border border-red-500/40 bg-red-500/15 p-3 text-sm text-red-100">
            Zeit war abgelaufen. Die Session wird unabhängig von der Punktzahl als nicht bestanden
            gewertet.
          </div>
        ) : null}

        <p className="text-xs text-muted-foreground">
          Die Bewertung wurde automatisch erstellt (KI oder Stichwortabgleich) und kann falsch
          sein. Maßgeblich ist die amtliche Musterlösung.
        </p>

        <div className="space-y-3">{config.renderResultQuestions(result)}</div>

        <div className="flex justify-end">
          <Button onClick={onClose}>Zurück zur Auswahl</Button>
        </div>
      </CardContent>
    </Card>
  );
}

export function ReferenceSolution({ children }: { children: ReactNode }) {
  return (
    <div className="mt-3 rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-3">
      <p className="text-xs font-medium text-emerald-200">Musterlösung</p>
      <div className="mt-1.5 text-sm leading-relaxed text-emerald-100">{children}</div>
    </div>
  );
}

export function ResultFeedback({ correct, feedback }: { correct: boolean; feedback: string }) {
  return (
    <div className="mt-3 flex items-center gap-2 text-sm">
      {correct ? (
        <CheckCircle2 className="size-4 shrink-0 text-emerald-300" />
      ) : (
        <XCircle className="size-4 shrink-0 text-red-300" />
      )}
      <span>{feedback}</span>
    </div>
  );
}

function ResultKpi({
  label,
  value,
  accentClass = "text-foreground",
}: {
  label: string;
  value: string;
  accentClass?: string;
}) {
  return (
    <div className="rounded-lg border border-white/10 bg-background/40 p-3">
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className={`mt-1 text-sm font-semibold ${accentClass}`}>{value}</p>
    </div>
  );
}

function BusyLabel({ children, className = "" }: { children: ReactNode; className?: string }) {
  return (
    <span className={`inline-flex items-center gap-2 ${className}`}>
      <Loader2 className="size-4 animate-spin" />
      {children}
    </span>
  );
}
