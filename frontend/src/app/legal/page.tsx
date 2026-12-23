import type { Metadata } from "next";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export const metadata: Metadata = {
  title: "Rechtliches – Easy SKS",
};

const CATALOGUE_URL =
  "https://www.elwis.de/DE/Sportschifffahrt/Sportbootfuehrerscheine/Fragenkatalog-SKS/Fragenkatalog-SKS-node.html";
const CHART_TASKS_URL =
  "https://www.elwis.de/DE/Sportschifffahrt/Sportbootfuehrerscheine/Navigationsaufgaben-SKS.pdf?__blob=publicationFile&v=3";
const OPENAI_DATA_URL = "https://developers.openai.com/api/docs/guides/your-data";
const REPOSITORY_URL = "https://github.com/FinnLinde/easy-sks";

export default function LegalPage() {
  return (
    <div className="mx-auto w-full max-w-3xl space-y-6 px-4 py-6 md:py-8">
      <h1 className="text-2xl font-semibold tracking-tight md:text-3xl">Rechtliches</h1>

      <Section id="quellen" title="Quellen der Prüfungsinhalte">
        <p>
          Fragen, Musterantworten und Abbildungen:{" "}
          <ExternalLink href={CATALOGUE_URL}>Fragenkatalog SKS</ExternalLink>, Stand
          1. Juli 2006, herausgegeben vom Bundesministerium für Verkehr, Bau und
          Stadtentwicklung in Zusammenarbeit mit der Wasser- und Schifffahrtsverwaltung
          des Bundes, dem Deutschen Motoryachtverband und dem Deutschen Segler-Verband.
        </p>
        <p>
          Kartenaufgaben mit Lösungen:{" "}
          <ExternalLink href={CHART_TASKS_URL}>Navigationsaufgaben SKS</ExternalLink>,
          Wasserstraßen- und Schifffahrtsverwaltung des Bundes.
        </p>
        <p>Quelle: www.elwis.de. © Wasserstraßen- und Schifffahrtsverwaltung des Bundes.</p>
        <p>
          Fragen, Musterantworten und Aufgabentexte sind im Wortlaut übernommen.
          Kurzantworten und die Zuordnung zu Prüfungsbögen sind eigene Ergänzungen. Die
          Lösungen der Kartenaufgaben sind für die Anzeige neu formatiert und vereinzelt
          erläutert; der amtliche Wortlaut steht im verlinkten PDF.
        </p>
      </Section>

      <Section id="hinweise" title="Kein amtliches Angebot">
        <p>
          Easy SKS ist eine private, inoffizielle Lernhilfe und steht in keiner
          Verbindung zu den genannten Behörden und Verbänden. Automatische Bewertungen
          können falsch sein. Maßgeblich sind die amtlichen Unterlagen in ihrer aktuellen
          Fassung.
        </p>
      </Section>

      <Section id="datenschutz" title="Datenschutz">
        <p>
          Lernfortschritt, Antworten und Einstellungen liegen in deiner lokalen Datenbank.
          Es gibt kein Tracking, keine Analyse-Dienste und kein Benutzerkonto. Der
          OpenAI-Key wird dort im Klartext gespeichert.
        </p>
        <p>
          Nur wenn du KI-Funktionen aktivierst, sendet die App Frage, Musterlösung, deine
          Antwort und Sprachaufnahmen mit deinem eigenen API-Key an OpenAI. Die
          Speicherung der Antworten als Anwendungsdaten ist abgeschaltet. Laut OpenAI
          werden API-Daten standardmäßig nicht zum Training verwendet; Textanfragen können
          zur Missbrauchserkennung bis zu 30 Tage gespeichert werden (
          <ExternalLink href={OPENAI_DATA_URL}>Angaben von OpenAI</ExternalLink>, Stand
          Dezember 2026).
        </p>
      </Section>

      <Section id="lizenz" title="Lizenz">
        <p>
          Der Quellcode steht unter der MIT-Lizenz, die amtlichen Prüfungsinhalte sind
          davon ausgenommen. Details stehen im{" "}
          <ExternalLink href={REPOSITORY_URL}>Repository</ExternalLink>.
        </p>
      </Section>
    </div>
  );
}

function Section({
  id,
  title,
  children,
}: {
  id: string;
  title: string;
  children: React.ReactNode;
}) {
  return (
    <Card id={id} className="scroll-mt-20">
      <CardHeader>
        <CardTitle>{title}</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3 text-sm leading-relaxed text-muted-foreground">
        {children}
      </CardContent>
    </Card>
  );
}

function ExternalLink({ href, children }: { href: string; children: React.ReactNode }) {
  return (
    <a href={href} target="_blank" rel="noreferrer" className="underline">
      {children}
    </a>
  );
}
