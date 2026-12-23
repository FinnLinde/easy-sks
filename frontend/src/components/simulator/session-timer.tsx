"use client";

import { useEffect, useState } from "react";
import { Clock3 } from "lucide-react";

export function SessionTimer({ deadlineAt, timeOver }: { deadlineAt: string; timeOver: boolean }) {
  const [now, setNow] = useState(() => Date.now());

  useEffect(() => {
    const intervalId = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(intervalId);
  }, []);

  const remainingSeconds = Math.max(
    0,
    Math.floor((new Date(deadlineAt).getTime() - now) / 1000)
  );
  const isOver = timeOver || remainingSeconds <= 0;

  return (
    <div className="rounded-lg border border-white/10 bg-background/40 p-3">
      <div className="flex items-center justify-between text-sm">
        <span className="inline-flex items-center gap-2 text-muted-foreground">
          <Clock3 className="size-4" />
          Restzeit
        </span>
        <span className={`font-semibold ${isOver ? "text-red-200" : "text-foreground"}`}>
          {formatDuration(remainingSeconds)}
        </span>
      </div>
      {isOver ? (
        <p className="mt-2 text-xs text-red-200">
          Zeit ist abgelaufen. Du kannst weiterschreiben, aber das Ergebnis wird als nicht
          bestanden markiert.
        </p>
      ) : null}
    </div>
  );
}

function formatDuration(totalSeconds: number): string {
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
}
