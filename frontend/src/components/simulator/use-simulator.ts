import { useState } from "react";
import { useAsyncData } from "@/hooks/use-async-data";

export type SimulatorTemplate = {
  sheet_number: number;
  display_name: string;
  time_limit_minutes: number;
};

export type SimulatorQuestion = { student_answer: string };

export type SimulatorSession<Q> = {
  session_id: string;
  sheet_number: number;
  deadline_at: string;
  time_over: boolean;
  questions: Q[];
};

export type SimulatorHistoryItem = {
  session_id: string;
  sheet_number: number;
  started_at: string;
  total_score?: number | null;
  max_score?: number | null;
  passed?: boolean | null;
  time_over: boolean;
};

export type SimulatorResult = {
  sheet_number: number;
  total_score: number;
  max_score: number;
  pass_score_threshold: number;
  passed: boolean;
  time_over: boolean;
};

export type SimulatorApi<T, Q, R> = {
  loadSetup: () => Promise<{ templates: T[]; history: SimulatorHistoryItem[] }>;
  start: (sheetNumber: number) => Promise<SimulatorSession<Q>>;
  saveAnswer: (sessionId: string, questionId: string, answer: string) => Promise<void>;
  submit: (sessionId: string) => Promise<R>;
  getResult: (sessionId: string) => Promise<R>;
  questionId: (question: Q) => string;
};

type PendingAction = "start" | "save" | "submit" | "result";

export function useSimulator<
  T extends SimulatorTemplate,
  Q extends SimulatorQuestion,
  R extends SimulatorResult,
>(api: SimulatorApi<T, Q, R>) {
  const setup = useAsyncData(api.loadSetup);
  const [session, setSession] = useState<SimulatorSession<Q> | null>(null);
  const [result, setResult] = useState<R | null>(null);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [dirtyIds, setDirtyIds] = useState<ReadonlySet<string>>(new Set());
  const [pending, setPending] = useState<PendingAction | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  async function run(action: PendingAction, errorMessage: string, task: () => Promise<void>) {
    setPending(action);
    setActionError(null);
    try {
      await task();
    } catch {
      setActionError(errorMessage);
    } finally {
      setPending(null);
    }
  }

  async function saveAnswers(sessionId: string, questionIds: Iterable<string>) {
    for (const id of questionIds) {
      await api.saveAnswer(sessionId, id, answers[id] ?? "");
      setDirtyIds((current) => new Set([...current].filter((dirtyId) => dirtyId !== id)));
    }
  }

  const start = (sheetNumber: number) =>
    run("start", "Die Simulation konnte nicht gestartet werden.", async () => {
      const next = await api.start(sheetNumber);
      setAnswers(
        Object.fromEntries(
          next.questions.map((question) => [api.questionId(question), question.student_answer])
        )
      );
      setDirtyIds(new Set());
      setCurrentIndex(0);
      setSession(next);
    });

  const changeAnswer = (questionId: string, value: string) => {
    setAnswers((current) => ({ ...current, [questionId]: value }));
    setDirtyIds((current) => new Set(current).add(questionId));
  };

  const goTo = (index: number) =>
    run("save", "Antwort konnte nicht gespeichert werden.", async () => {
      if (!session) return;
      await saveAnswers(session.session_id, dirtyIds);
      setCurrentIndex(Math.max(0, Math.min(session.questions.length - 1, index)));
    });

  const submit = () =>
    run("submit", "Die Abgabe ist fehlgeschlagen.", async () => {
      if (!session) return;
      await saveAnswers(session.session_id, dirtyIds);
      setResult(await api.submit(session.session_id));
      setSession(null);
      setup.reload();
    });

  const openResult = (sessionId: string) =>
    run("result", "Ergebnis konnte nicht geladen werden.", async () => {
      setResult(await api.getResult(sessionId));
    });

  return {
    setup,
    session,
    result,
    currentIndex,
    answers,
    dirtyIds,
    pending,
    error: actionError ?? (setup.failed ? "Fehler beim Laden der Aufgaben." : null),
    start,
    changeAnswer,
    goTo,
    submit,
    openResult,
    closeResult: () => setResult(null),
  };
}
