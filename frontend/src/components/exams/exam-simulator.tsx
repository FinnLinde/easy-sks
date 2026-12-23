"use client";

import { AlertTriangle, FileText } from "lucide-react";
import {
  ReferenceSolution,
  ResultFeedback,
  Simulator,
  type SimulatorConfig,
} from "@/components/simulator/simulator";
import { SpeechAnswerInput } from "@/components/speech/speech-answer-input";
import { CardText } from "@/components/study/card-text";
import {
  getExamResult,
  listExamHistory,
  listExamTemplates,
  saveExamAnswer,
  startExamSession,
  submitExamSession,
  type ExamResult,
  type ExamSession,
  type ExamTemplate,
} from "@/services/exam/exam-service";

const REQUIRED_QUESTIONS = 30;

const config: SimulatorConfig<ExamTemplate, ExamSession["questions"][number], ExamResult> = {
  api: {
    loadSetup: async () => {
      const [templates, history] = await Promise.all([listExamTemplates(), listExamHistory()]);
      return { templates, history };
    },
    start: startExamSession,
    saveAnswer: saveExamAnswer,
    submit: submitExamSession,
    getResult: getExamResult,
    questionId: (question) => question.card_id,
  },
  title: "Prüfungssimulation",
  subtitle: "30 Fragen, je 2 Punkte. Bestanden ab 39 von 60 Punkten.",
  startTitle: "Prüfung starten",
  sheetLabel: "Prüfungsbogen",
  sheetName: "Prüfungsbogen",
  historyTitle: "Prüfungshistorie",
  historyEmpty: "Noch keine abgeschlossenen Prüfungen.",
  questionLabel: "Frage",
  submitLabel: "Prüfung abgeben",
  resultIcon: FileText,
  templateSize: (template) => `${template.question_count} Fragen`,
  facts: (template) => [
    ["Zeitlimit", `${template.time_limit_minutes} Minuten`],
    ["Fragen", String(template.question_count)],
    ["Bestehen", "39 / 60 Punkte"],
  ],
  canStart: (template) => template.question_count === REQUIRED_QUESTIONS,
  setupNotice: (template) =>
    template.question_count !== REQUIRED_QUESTIONS ? (
      <p className="text-sm text-amber-200">
        Dieser Bogen ist unvollständig ({template.question_count}/{REQUIRED_QUESTIONS} Fragen) und
        kann nicht gestartet werden.
      </p>
    ) : null,
  questionNumber: (question) => question.question_number,
  renderQuestion: (question) => (
    <CardText
      text={question.question_text}
      className="rounded-lg border border-white/10 bg-background/40 p-4 text-sm leading-relaxed"
    />
  ),
  renderAnswerInput: (props) => (
    <SpeechAnswerInput
      {...props}
      label="Deine Antwort"
      rows={9}
      textareaClassName="min-h-44"
      placeholder="Schreibe hier deine Antwort..."
    />
  ),
  renderResultQuestions: (result) =>
    result.questions.map((question) => (
      <div
        key={question.card_id}
        className="rounded-lg border border-white/10 bg-background/40 p-4"
      >
        <div className="mb-2 flex items-start justify-between gap-3">
          <div className="text-sm font-medium">
            <p>Frage {question.question_number}</p>
            <CardText text={question.question_text} className="mt-1" />
          </div>
          <span className="shrink-0 text-sm font-semibold">{question.score} / 2</span>
        </div>

        <p className="text-xs text-muted-foreground">Deine Antwort</p>
        <p className="mt-1 whitespace-pre-wrap text-sm">
          {question.student_answer || "(Keine Antwort)"}
        </p>

        <ReferenceSolution>
          <CardText text={question.reference_answer} />
        </ReferenceSolution>

        <ResultFeedback correct={question.is_correct} feedback={question.feedback} />

        {question.errors.length ? (
          <ul className="mt-2 space-y-1 text-xs text-amber-100">
            {question.errors.map((entry, index) => (
              <li key={index} className="flex items-start gap-1">
                <AlertTriangle className="mt-0.5 size-3 shrink-0" />
                <span>{entry}</span>
              </li>
            ))}
          </ul>
        ) : null}
      </div>
    )),
};

export function ExamSimulator() {
  return <Simulator config={config} />;
}
