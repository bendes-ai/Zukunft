# Persönlicher Assistent (Prototyp)

Ein Bot, dem du per Telegram vom Handy schreibst und der Kleinkram für dich erledigt: Aufgaben und Erinnerungen, Notizen, Ausgaben, Interessenten (Leads), Content-Ideen, Video-Skripte, Meeting-Zusammenfassungen, ein Morgen-Briefing und einen Wochenrückblick.

Technisch ist es das, was auf Instagram oft als „mein KI-Bot erledigt alles“ gezeigt wird: **Claude Code** auf deinem Computer, mit **Skills** (festgelegte Abläufe), einer **Datenablage** und der offiziellen **Telegram-Anbindung** (Claude Code Channels).

## So sieht das im Alltag aus

| Du schreibst in Telegram | Der Assistent |
|---|---|
| „Erinner mich Freitag an die Gewerbeanmeldung“ | legt Aufgabe an: „Aufgabe 3 angelegt, fällig 11.12.2026“ |
| „12,99 Canva Abo“ | erfasst die Ausgabe als Abo unter Werkzeuge |
| „Anna von Insta fragt nach der Checkliste“ | legt einen Lead an, Nachfassen in 2 Tagen |
| „Was schreib ich Anna?“ | entwirft eine kurze Antwort, die du selbst abschickst |
| „Idee: Reel über die 3 größten Fehler beim ersten E-Book“ | speichert die Content-Idee |
| „Schreib mir ein Shorts-Skript zu Idee 2“ | Skript plus fertigen Gemini-Prompt für Thumbnail und Voiceover |
| Mitschrift eines Telefonats | Zusammenfassung, Aufgaben, offene Fragen |
| „Was steht heute an?“ | Briefing mit fälligen Aufgaben, Leads, Content und Ausgaben |
| „Schick mir jeden Morgen um 7 das Briefing“ | richtet eine tägliche Erinnerung ein |

## Was der Assistent bewusst nicht tut

- Nichts in deinem Namen verschicken (keine E-Mails, keine DMs an Kunden, keine Posts). Er entwirft, du schickst.
- Keine Zahlungen, Käufe oder Kündigungen.
- Keine Trading- oder Anlageempfehlungen, keine Steuer- oder Rechtsberatung.
- Nur du kannst ihm schreiben (Telegram-Allowlist).

## Was du brauchst

- Deinen Computer (Mac, Linux oder Windows), der läuft, wenn du den Bot nutzen willst. Ist er aus oder Claude Code geschlossen, antwortet der Bot nicht; deine Nachrichten bleiben aber in Telegram stehen.
- Ein **Claude-Abo** (Pro oder Max) oder einen API-Zugang. Weitere Kosten fallen nicht an.
- **Claude Code** ([Installation](https://code.claude.com/docs/de/quickstart)), **Bun** ([bun.sh](https://bun.sh), wird vom Telegram-Plugin gebraucht) und **Python 3**.
- Die **Telegram-App**.

## Einrichtung (einmalig, ca. 30 Minuten)

1. **Repository holen:** `git clone https://github.com/bendes-ai/Zukunft.git` und in den Ordner `Zukunft/assistent` wechseln.
2. **Telegram-Bot anlegen:** In Telegram [@BotFather](https://t.me/BotFather) öffnen, `/newbot` senden, einen Namen und einen Benutzernamen mit Endung `bot` wählen. Den Token kopieren. Den Token niemandem zeigen und nirgends hochladen.
3. **Plugin installieren:** Im Ordner `assistent` `claude` starten und eingeben:
   ```
   /plugin install telegram@claude-plugins-official
   ```
   Als Bereich „user“ wählen. Falls der Marktplatz fehlt: `/plugin marketplace add anthropics/claude-plugins-official` und erneut installieren.
4. **Token hinterlegen:** `/telegram:configure <dein-token>`
5. **Mit Telegram starten:** Claude Code beenden und neu starten mit
   ```bash
   ./start.sh
   ```
   (Unter Windows in PowerShell: `claude --add-dir ../plan --channels plugin:telegram@claude-plugins-official`)
6. **Koppeln:** In Telegram deinem Bot eine Nachricht schicken. Er antwortet mit einem Code. In Claude Code eingeben:
   ```
   /telegram:access pair <code>
   /telegram:access policy allowlist
   ```
   Ab jetzt reagiert der Bot nur noch auf dich.
7. **Erster Test:** In Telegram „Was steht heute an?“ schreiben. Wenn Claude Code beim ersten Mal um Erlaubnis für das Antworten oder für das Datenwerkzeug fragt, im Terminal erlauben (am besten „nicht mehr fragen“).
8. **Budget setzen (optional):** „Mein Monatsbudget fürs Nebengewerbe ist 50 €“.

Tipp: Den Computer so einstellen, dass er nicht in den Ruhezustand geht, solange der Bot laufen soll. Das Terminal mit dem Bot einfach offen lassen.

## Aufbau

```
assistent/
├── CLAUDE.md               Rolle, Regeln und Grenzen des Assistenten
├── start.sh                Start mit Telegram-Anbindung
├── .claude/
│   ├── settings.json       erlaubte und verbotene Aktionen
│   └── skills/             ein Ordner pro Fähigkeit (aufgabe, ausgabe, lead, …)
├── werkzeuge/
│   ├── assistent.py        Datenwerkzeug (speichert und wertet aus)
│   └── test_assistent.py   Tests
└── daten/                  deine Daten als CSV, bleiben auf deinem Computer
```

Das Datenwerkzeug funktioniert auch ohne Bot direkt im Terminal, zum Beispiel:

```bash
python3 werkzeuge/assistent.py aufgabe neu "Lead-Magnet entwerfen" --faellig morgen
python3 werkzeuge/assistent.py ausgabe neu 12,99 "Canva" --kategorie Werkzeuge --abo
python3 werkzeuge/assistent.py briefing
```

Tests: `python3 -m unittest discover -s werkzeuge`

## Datenschutz

Das Repository ist **öffentlich**. Deshalb ist der Ordner `daten/` von Git ausgeschlossen: Deine Aufgaben, Ausgaben und Leads bleiben nur auf deinem Computer. Für eine Sicherung den Ordner ab und zu in einen privaten Cloud-Speicher kopieren. Bei Leads nur Name, Kontaktweg und das Nötigste speichern.

Deine Nachrichten an den Bot gehen über Telegram und Anthropic (für Claude). Passwörter, Bankdaten und Gesundheitsdaten deshalb nicht in den Chat schreiben.

## Ausbaustufen (wenn der Start gut läuft)

1. **Kalender und E-Mail anbinden** (Google Kalender, Gmail als Konnektor), damit das Briefing Termine enthält und Antworten als Entwurf im Postfach landen.
2. **Kennzahlen automatisch holen** (MailerLite-Abonnenten, Digistore24-Verkäufe) statt sie im Wochenrückblick abzufragen.
3. **Mietserver** für 24/7-Betrieb, falls du den Bot täglich nutzt und er auch nachts antworten soll.
4. **Gemini anbinden** für Bilder und Voiceover direkt aus dem Chat, statt den Prompt in die Gemini-App zu kopieren.
5. **Kleines Dashboard** (Ausgaben, Leads, Content) als Webseite, wie in den Instagram-Beispielen.

Quellen: [Claude Code Channels (Telegram)](https://code.claude.com/docs/de/channels), [Geplante Aufgaben in Claude Code](https://code.claude.com/docs/en/scheduled-tasks), [Skills](https://code.claude.com/docs/de/skills).
