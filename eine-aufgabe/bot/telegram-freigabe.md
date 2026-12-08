# Telegram-Freigabe: aus einer Nachricht wird eine Aufgabenliste, aber nur nach JA

Ein einziger Workflow: `eine-aufgabe-freigabe` (Datei `n8n-telegram-freigabe.json`).
Er ist beim Import **inaktiv** und enthält **keine Zugangsdaten**.
Er kann genau eine Sache: nach deinem JA ein paar Zeilen an `tasks.md` anhängen.

## Die sechs Schritte

1. **Text oder Voice in Telegram.** Du schreibst deinem eigenen Telegram-Bot eine Nachricht, zum Beispiel „Steuerordner sortieren und Zahnarzt anrufen“. Eine Sprachnachricht kommt auch an, wird aber noch nicht abgeschrieben: Es erscheint der Hinweis „Sprachnachricht: Transkription noch nicht eingerichtet“ [MANUELL: Transkription erst später, als eigener Knoten].
2. **n8n speichert.** n8n nimmt die Nachricht an und speichert jede Ausführung in seinem Ausführungsprotokoll (Einstellung im Workflow: erfolgreiche und manuelle Ausführungen werden gespeichert). Dort kannst du jeden Schritt nachlesen. Das ist das Log aus Regel 5.
3. **Das Modell liefert nur eine Aufgabenliste.** Der Knoten „Modell-Platzhalter“ macht aus dem Text eine Liste mit höchstens 10 Punkten. Im Moment ist er ein einfacher Code-Knoten ohne KI und ohne Token. Später kann dort ein Modell stehen, aber es darf weiterhin nur eine Liste zurückgeben, nichts anderes.
4. **Frage JA oder NEIN.** Der Bot schickt dir die Liste und fragt: „In tasks.md speichern?“ mit den Knöpfen JA und NEIN. Er wartet höchstens 60 Minuten. Je nach n8n-Version öffnet ein Knopf kurz eine Bestätigungsseite im Browser; wenn deine Version im Knoten die Option „Approve Within Chat“ anbietet, geht es direkt im Chat.
5. **Nur JA schreibt tasks.md.** Nur wenn du JA tippst, wird die Liste mit Datum an `tasks.md` angehängt. Bei NEIN oder ohne Antwort passiert nichts.
6. **Niemals Mail, Kalender oder Zahlung.** Im Workflow gibt es keinen Knoten für E-Mail, Kalender, Zahlung, Löschen oder Instagram. Wer so einen Knoten ergänzt, baut einen anderen Workflow, nicht diesen.

## Die Knoten im Workflow

| Nr. | Knoten | Was er tut |
|---|---|---|
| 1 | Telegram Trigger | Nimmt nur Nachrichten aus deinem Chat an (Feld „Restrict to Chat IDs“). |
| 2 | Text weitergeben | Holt Text und Chat-ID aus der Nachricht, sonst nichts. |
| 3 | Modell-Platzhalter | Macht aus dem Text eine Liste. Kein Token, kein Netzwerk. |
| 4 | Frage JA/NEIN | Schickt die Liste und wartet auf JA oder NEIN, höchstens 60 Minuten. |
| 5 | IF: nur bei JA | Lässt nur ein ausdrückliches JA durch. NEIN und „keine Antwort“ enden hier. |
| 6 | Schreibe tasks.md | Drei kleine Knoten hintereinander: Eintrag bauen, in Text umwandeln, an die Datei anhängen. |

Schritt 6 besteht aus drei Knoten, weil n8n eine Datei nur aus einem fertigen Dateiobjekt schreiben kann.
Alle drei liegen hinter dem JA-Ausgang. Der NEIN-Ausgang ist mit nichts verbunden.

## Einrichten (einmal, durch einen Menschen)

1. n8n läuft auf deinem eigenen Computer und ist für Telegram über eine öffentliche HTTPS-Adresse erreichbar [MANUELL: HTTPS-Adresse oder Tunnel].
2. In n8n: Workflows → Import from File → `n8n-telegram-freigabe.json`.
3. Telegram-Credential in n8n anlegen und den Bot-Token nur dort eintragen. In den Knoten „Telegram Trigger“ und „Frage JA/NEIN“ diese Credential auswählen.
4. Im Knoten „Telegram Trigger“ unter „Restrict to Chat IDs“ den Platzhalter `[MANUELL: Chat-ID nur in n8n eintragen]` durch deine Chat-ID ersetzen. Solange der Platzhalter dort steht, nimmt der Workflow keine einzige Nachricht an.
5. Im Knoten „Schreibe tasks.md“ den Pfad setzen. Ab n8n 2.0 darf n8n standardmäßig nur in `~/.n8n-files` schreiben, deshalb liegt `tasks.md` dort: `[MANUELL: Home-Ordner]/.n8n-files/tasks.md`, zum Beispiel mit deinem echten Benutzerordner.
6. Erst testen (unten), dann aktivieren bzw. veröffentlichen.

## Testfall

Vorher: `tasks.md` gibt es noch nicht, oder du merkst dir die letzte Zeile.

1. In n8n den Workflow öffnen und „Test workflow“ bzw. „Execute workflow“ klicken. n8n wartet jetzt auf eine Nachricht.
2. In Telegram an deinen Bot schreiben:
   `Steuerordner sortieren und Zahnarzt anrufen. Angebot für das Gartenhaus vergleichen`
3. Erwartet in Telegram: eine Nachricht mit
   ```
   - [ ] Steuerordner sortieren
   - [ ] Zahnarzt anrufen
   - [ ] Angebot für das Gartenhaus vergleichen
   ```
   und den Knöpfen JA und NEIN.
4. JA tippen.
5. Erwartet in `tasks.md` ein neuer Block:
   ```
   ## 2026-12-08 08:15 (Telegram, freigegeben)
   - [ ] Steuerordner sortieren
   - [ ] Zahnarzt anrufen
   - [ ] Angebot für das Gartenhaus vergleichen
   ```
   Datum und Uhrzeit sind die echten Werte deines Tests.
6. In n8n unter „Executions“ ist die Ausführung grün und zeigt jeden Knoten.

## Abbruch ohne JA

Zweimal prüfen, beide Male muss `tasks.md` unverändert bleiben:

- **NEIN:** Testfall bis Schritt 3 wiederholen, dann NEIN tippen. Die Ausführung endet im Knoten „IF: nur bei JA“ auf dem NEIN-Ausgang. Die Schreib-Knoten laufen nicht.
- **Keine Antwort:** Testfall bis Schritt 3 wiederholen und nichts tippen. Nach 60 Minuten läuft die Ausführung ohne Antwort weiter, das IF sieht kein JA, und es wird nichts geschrieben.

Prüfen mit der Zeilenzahl vorher und nachher, zum Beispiel `wc -l ~/.n8n-files/tasks.md`.
Ändert sie sich ohne JA, Workflow sofort deaktivieren und den Fehler suchen, bevor er wieder läuft.

## Was dieser Workflow nie tut

- keine Mail, kein Kalendereintrag, keine Zahlung, nichts löschen
- kein Instagram, kein Login mit Passwort
- kein Modellaufruf, solange der Platzhalter drin ist
- keine Nachricht an andere Chats als deinen eigenen
