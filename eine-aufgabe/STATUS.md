# STATUS – Eine Aufgabe

Startpaket, Stand 8. Dezember 2026. Eine Zeile pro Datei, in der Reihenfolge, in der sie gebaut wurde.
„Lücke“ heißt: Die Datei ist fertig, enthält aber [MANUELL]-Felder, die nur ein Mensch füllen kann.
Punkte 1 bis 8 sind das Startpaket, „Zusatz“ ist der tägliche Frage-Bot.
Die letzte Zeile liest der tägliche Bot jeden Morgen vor, deshalb steht unter der Tabelle nichts mehr.

Geprüft in der Nacht: Beide Workflows lassen sich in n8n 2.50.8 importieren und bleiben inaktiv.
Mit Testdaten statt Telegram lief die Logik durch: JA hängt drei Aufgaben an `tasks.md` an, NEIN und „keine Antwort“ schreiben nichts.
Der tägliche Workflow schreibt mit Antwort genau einen Tagebuch-Eintrag und ohne Antwort nichts; Befehle im Antworttext werden nicht ausgeführt.

| Punkt | Datei | fertig oder Lücke | Was der Mensch morgen tun muss |
|---|---|---|---|
| 2 | guide/7-regeln.md | fertig | Einmal laut lesen; nichts auszufüllen. |
| 3 | site/index.html | Lücke | Formular-Dienst wählen und `[MANUELL: Formular-URL]` im `action` ersetzen; Seite hochladen; Guide-URL notieren. |
| 4 | site/impressum.html und site/datenschutz.html | Lücke | Name, Anschrift, E-Mail, Gewerbe ja/nein und DM-Tool echt eintragen; Hoster und Formular-Dienst erst nach Wahl ergänzen; im DM-Tool Löschung nach 30 Tagen einstellen; vor Veröffentlichung prüfen lassen. |
| 5 | instagram/reel-und-texte.md | Lücke | Reel mit eigener Stimme aufnehmen (Bildschirm und Hände, erfundene Namen); in der DM `[MANUELL: Guide-URL]` ersetzen; Checkliste am Dateiende abhaken. |
| 6 | bot/telegram-freigabe.md | Lücke | HTTPS-Adresse für n8n festlegen, Chat-ID und tasks.md-Pfad in n8n eintragen; Testfall und beide Abbruch-Tests einmal durchspielen. |
| 7 | bot/n8n-telegram-freigabe.json | Lücke | In n8n importieren (bleibt inaktiv); Telegram-Credential auswählen; Chat-ID und tasks.md-Pfad nur in n8n eintragen; erst nach bestandenem Test aktivieren. |
| Zusatz | bot/taeglich.py | fertig | Einmal `python3 bot/taeglich.py` ausführen: Der Text erscheint nur auf der Konsole, ohne Token. Weil das Repo öffentlich ist, `eine-aufgabe/bot/tagebuch.md` in die `.gitignore` eintragen, bevor die erste Antwort kommt. |
| Zusatz | bot/n8n-taeglich.json | Lücke | Importieren (bleibt inaktiv); in den Knoten „Tagesstand lesen“ und „Ins Tagebuch“ den Repo-Ordner eintragen; Chat-ID im Knoten „Frage senden“ nur in n8n eintragen; Execute Command in n8n freischalten (NODES_EXCLUDE); erst nach Testlauf aktivieren. |
| 8 | MORGEN.md | fertig | Schritte 1 bis 11 der Reihe nach abarbeiten, dann die 8 Prüffragen beantworten. |
| 1 | STATUS.md | fertig | Alle 8 Punkte sind geführt. Morgen mit MORGEN.md Schritt 1 anfangen. |
