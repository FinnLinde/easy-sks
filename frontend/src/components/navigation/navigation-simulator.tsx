"use client";

import { Compass, Info } from "lucide-react";
import Markdown from "react-markdown";
import {
  ResultFeedback,
  Simulator,
  type SimulatorConfig,
} from "@/components/simulator/simulator";
import {
  getNavigationResult,
  listNavigationHistory,
  listNavigationTemplates,
  saveNavigationAnswer,
  startNavigationSession,
  submitNavigationSession,
  type NavigationResult,
  type NavigationSession,
  type NavigationTemplate,
} from "@/services/navigation/navigation-service";

const config: SimulatorConfig<
  NavigationTemplate,
  NavigationSession["questions"][number],
  NavigationResult
> = {
  api: {
    loadSetup: async () => {
      const [templates, history] = await Promise.all([
        listNavigationTemplates(),
        listNavigationHistory(),
      ]);
      return { templates, history };
    },
    start: startNavigationSession,
    saveAnswer: saveNavigationAnswer,
    submit: submitNavigationSession,
    getResult: getNavigationResult,
    questionId: (question) => question.task_id,
  },
  title: "Navigationsaufgaben",
  subtitle: "16–18 Aufgaben pro Bogen, 30 Punkte. Bestanden ab 21 Punkten.",
  startTitle: "Aufgabe starten",
  sheetLabel: "Aufgabenbogen",
  sheetName: "Navigationsaufgabe",
  historyTitle: "Aufgabenhistorie",
  historyEmpty: "Noch keine abgeschlossenen Navigationsaufgaben.",
  questionLabel: "Aufgabe",
  submitLabel: "Aufgabe abgeben",
  resultIcon: Compass,
  templateSize: (template) => `${template.task_count} Aufgaben`,
  facts: (template) => [
    ["Zeitlimit", `${template.time_limit_minutes} Minuten`],
    ["Aufgaben", String(template.task_count)],
    ["Punkte", String(template.total_points)],
    ["Bestehen", "21 / 30 Punkte"],
  ],
  canStart: (template) => template.task_count > 0,
  setupNotice: () => (
    <div className="flex items-start gap-3 rounded-lg border border-sky-500/30 bg-sky-500/10 p-4 text-sm text-sky-100">
      <Info className="mt-0.5 size-4 shrink-0" />
      <p>
        Halte <strong>Übungskarte 49 (INT 1463)</strong>, Kursdreieck, Anlegedreieck und Zirkel
        bereit.
      </p>
    </div>
  ),
  questionNumber: (question) => question.task_number,
  questionBadge: (question) => (
    <span className="rounded-full border border-white/10 bg-background/40 px-2.5 py-0.5 text-xs font-medium">
      {question.points} {question.points === 1 ? "Punkt" : "Punkte"}
    </span>
  ),
  renderQuestion: (question) => (
    <>
      <div className="rounded-lg border border-sky-500/20 bg-sky-500/5 p-4 text-sm leading-relaxed">
        {question.context}
      </div>

      {question.sub_questions.length > 0 && (
        <ul className="space-y-1.5 text-sm">
          {question.sub_questions.map((subQuestion, index) => (
            <li key={index} className="flex items-start gap-2">
              <span className="shrink-0 rounded bg-white/10 px-1.5 py-0.5 text-xs font-medium">
                {subQuestion.points} Pt.
              </span>
              <span>{subQuestion.text}</span>
            </li>
          ))}
        </ul>
      )}
    </>
  ),
  renderAnswerInput: ({ value, onChange, disabled }) => (
    <label className="flex flex-col gap-2">
      <span className="text-sm text-muted-foreground">Deine Antwort</span>
      <textarea
        value={value}
        onChange={(event) => onChange(event.target.value)}
        className="min-h-24 w-full rounded-lg border border-white/15 bg-background/50 p-3 text-sm outline-none transition-colors focus:border-sky-400"
        placeholder="Trage hier deine Antwort ein..."
        disabled={disabled}
      />
    </label>
  ),
  renderResultQuestions: (result) =>
    result.questions.map((question) => (
      <div
        key={question.task_id}
        className="rounded-lg border border-white/10 bg-background/40 p-4"
      >
        <div className="mb-3 flex items-start justify-between gap-3">
          <p className="text-sm font-medium">Aufgabe {question.task_number}</p>
          <span className="text-sm font-semibold">
            {question.score} / {question.max_score}
          </span>
        </div>

        <p className="text-sm leading-relaxed text-muted-foreground">{question.context}</p>

        {question.sub_questions.length > 0 && (
          <ul className="mt-2 space-y-1 text-sm text-muted-foreground">
            {question.sub_questions.map((subQuestion, index) => (
              <li key={index} className="flex items-start gap-1.5">
                <span>•</span>
                <span>{subQuestion}</span>
              </li>
            ))}
          </ul>
        )}

        <div className="mt-3">
          <p className="text-xs text-muted-foreground">Deine Antwort</p>
          <p className="mt-1 whitespace-pre-wrap text-sm">
            {question.student_answer || "(Keine Antwort)"}
          </p>
        </div>

        <div className="mt-3 rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-3">
          <p className="text-xs font-medium text-emerald-200">Musterlösung</p>
          <div className="mt-1.5 text-sm leading-relaxed text-emerald-100 [&_strong]:text-emerald-50 [&_ul]:mt-1 [&_ul]:list-disc [&_ul]:pl-4 [&_ol]:mt-1 [&_ol]:list-decimal [&_ol]:pl-4 [&_li]:mt-0.5 [&_p+p]:mt-2">
            <Markdown>{question.solution_text}</Markdown>
          </div>
        </div>

        <ResultFeedback correct={question.is_correct} feedback={question.feedback} />
      </div>
    )),
};

export function NavigationSimulator() {
  return <Simulator config={config} />;
}
