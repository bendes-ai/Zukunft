---
name: aufgabe
description: Aufgabe oder Erinnerung anlegen, anzeigen oder abhaken. Nutzen, wenn Bernd etwas erledigen muss ("erinner mich", "muss noch", "todo", "erledigt", "was ist offen").
---

# Aufgabe

Werkzeug: `python3 werkzeuge/assistent.py aufgabe …`

- Neu: `aufgabe neu "<kurzer Text, mit Verb>" [--faellig <Datum>]`
  - Datum als JJJJ-MM-TT, TT.MM.JJJJ, `heute`, `morgen` oder `übermorgen`. Wochentage („Freitag“) selbst in ein Datum umrechnen (nächster solcher Tag).
- Anzeigen: `aufgabe liste` (offene), `aufgabe liste --alle`
- Abhaken: `aufgabe erledigt <Nummer>`. Wenn Bernd nur den Text nennt, erst `aufgabe liste` lesen und die passende Nummer wählen; bei mehreren Treffern nachfragen.

Formuliere den Aufgabentext so, dass er auch in zwei Wochen noch verständlich ist („Gewerbe online beim Gewerbeamt anmelden“ statt „Gewerbe“).
Wenn Bernd eine Uhrzeit nennt („um 15 Uhr erinnern“), lege zusätzlich eine einmalige Erinnerung mit den Zeitplan-Werkzeugen dieser Sitzung an, die ihm zur Uhrzeit per Telegram schreibt.
