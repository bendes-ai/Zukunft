# MORGEN – nur menschliche Schritte

Alles hier kann nur ein Mensch tun: Konten verbinden, prüfen, einmal testen.
Reihenfolge einhalten. Kein Schritt braucht ein Passwort, das du irgendwem gibst.

## Instagram und Seite

1. **Handle und Domain prüfen.** In Instagram nachsehen, ob `@eine.aufgabe` frei ist. Nur wenn es belegt ist, `@freigabe.zuerst` nehmen, keinen anderen Namen. Beim Domain-Anbieter deiner Wahl prüfen, ob `eineaufgabe.de` frei ist. Beides ist noch nicht reserviert.
2. **Postfach erst nach eigener Domain.** `hallo@eineaufgabe.de` ist nur ein Platzhalter. Das Postfach erst anlegen, wenn die Domain dir gehört. Danach die Adresse in `site/impressum.html` und `site/datenschutz.html` eintragen.
3. **Guide-URL in die DM setzen.** Die drei Dateien aus `site/` bei einem Hoster hochladen und die Adresse der Startseite notieren. Diese Adresse in `instagram/reel-und-texte.md` an der Stelle `[MANUELL: Guide-URL]` eintragen, genauso im DM-Tool.
4. **Instagram auf professionell.** In der Instagram-App das Konto auf „Professionell“ umstellen (Creator oder Business). Ohne das gibt es keine offizielle DM-Automatisierung.
5. **Automatisierung nur über offiziellen Login.** DMs nur über die Meta Business Suite oder über ManyChat einrichten, jeweils mit „Mit Instagram/Facebook anmelden“. Nie dein Instagram-Passwort in ein anderes Tool eintippen. Den Namen des gewählten Tools in `site/datenschutz.html` beim DM-Tool eintragen.
6. **Keyword BOT nur auf diesem einen Reel.** Die Regel „Kommentar enthält BOT → eine DM“ nur für das Reel aus `instagram/reel-und-texte.md` einschalten, nicht für alle Beiträge. Die DM ist genau der Text aus der Datei, mit STOP am Ende.
7. **Test mit zweitem Konto.** Mit einem zweiten, eigenen Instagram-Konto unter dem Reel „BOT“ kommentieren. Prüfen: Kommt genau eine DM? Stimmt der Link? Steht STOP drin? Dann mit dem zweiten Konto „STOP“ antworten und prüfen, dass danach nichts mehr kommt.
8. **Gewerbe und Impressum erst beim Verkauf.** Solange nichts verkauft wird, bleiben die Gewerbe-Felder leer statt erfunden. Vor dem ersten Verkauf: Gewerbe klären, Impressum vollständig ausfüllen und in der Caption „Anzeige“ als erste Zeile setzen. Ob die Seite schon vorher ein vollständiges Impressum braucht, klärt eine Fachperson, nicht diese Anleitung.

## Telegram-Bots

9. **Telegram-Bot über BotFather anlegen.** In Telegram den offiziellen Kontakt `@BotFather` öffnen (blauer Haken), `/newbot` senden, Namen vergeben. Den Token, den BotFather zeigt, nirgends abspeichern außer im nächsten Schritt.
10. **Chat-ID und Token nur in die n8n-Credential legen.** In n8n eine Telegram-Credential anlegen und den Token dort eintragen. Die Chat-ID nur in n8n selbst eintragen: im Freigabe-Workflow im Knoten „Telegram Trigger“ unter „Restrict to Chat IDs“, im täglichen Workflow im Knoten „Frage senden“. Nie in eine Datei, nie ins Repo, nie in einen Chat mit einer KI.
11. **Workflow erst nach einem Testlauf aktivieren.** Zuerst ohne Token im Terminal: `python3 eine-aufgabe/bot/taeglich.py`. Dieser Testlauf gibt nur den Text auf der Konsole aus, er sendet nichts. Weil das Repo öffentlich ist, vorher `eine-aufgabe/bot/tagebuch.md` in die `.gitignore` schreiben. Für den täglichen Workflow in n8n den Knoten Execute Command freischalten (ab n8n 2.0 gesperrt): `NODES_EXCLUDE='["n8n-nodes-base.localFileTrigger"]'`. Dann beide Workflows in n8n einmal von Hand testen (`bot/telegram-freigabe.md`, Abschnitte Testfall und Abbruch). Erst wenn alles stimmt, aktivieren bzw. veröffentlichen.

## 8 Prüffragen

Erst wenn alle acht mit Ja beantwortet sind, geht etwas live.

| Nr. | Frage | So prüfst du es |
|---|---|---|
| 1 | Alle 8 Dateien da? | `STATUS.md` führt die Punkte 1 bis 8 mit je einer Zeile, dazu zwei Zusatzzeilen für den täglichen Frage-Bot; jede genannte Datei liegt im Ordner `eine-aufgabe`. |
| 2 | Kein Passwort? | `grep -rni passw eine-aufgabe` findet nur Verbote, kein echtes Passwort. |
| 3 | Workflow inaktiv? | In beiden JSON-Dateien steht `"active": false`; in n8n ist der Schalter aus. |
| 4 | DM enthält STOP? | In `instagram/reel-und-texte.md` und im DM-Tool steht im DM-Text „STOP“. |
| 5 | Keine Geldzusage? | Reel, Caption, DM und Seite versprechen kein Einkommen, keine Reichweite, keine Ergebnisse. |
| 6 | Impressum leer statt erfunden? | In `site/impressum.html` stehen nur echte Angaben oder `[MANUELL: …]`, keine Beispieladresse. |
| 7 | Link noch Platzhalter? | Vor dem Posten darf `[MANUELL: Guide-URL]` nirgends mehr stehen; vorher darf nichts gepostet werden. |
| 8 | Test ohne JA schreibt nichts? | Freigabe-Test mit NEIN und ohne Antwort: `tasks.md` hat danach dieselbe Zeilenzahl wie vorher. |
