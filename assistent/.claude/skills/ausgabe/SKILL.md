---
name: ausgabe
description: Ausgaben erfassen, Monatsübersicht und Budget zeigen, Abos prüfen. Nutzen, wenn Bernd einen Betrag nennt ("12,99 Canva", "habe 30 € für … ausgegeben") oder nach Ausgaben, Budget oder Abos fragt.
---

# Ausgabe

Werkzeug: `python3 werkzeuge/assistent.py ausgabe …`

- Erfassen: `ausgabe neu <Betrag> "<Wofür>" [--kategorie <Kategorie>] [--datum <Datum>] [--abo]`
  - Betrag wie Bernd ihn schreibt (12,99 oder 12.99).
  - Kategorien möglichst aus dieser Liste: Werkzeuge, Werbung, Lernen, Technik, Gebühren, Büro, Sonstiges. Wenn Bernd privat und geschäftlich mischt, frag einmal nach und merke dir die Antwort per Notiz.
  - `--abo` bei allem, was monatlich wiederkommt.
- Monat: `ausgabe monat [JJJJ-MM]`
- Abos: `ausgabe abos` – nenne danach das teuerste Abo und frag, ob Bernd es noch braucht.
- Budget: `ausgabe budget <Betrag>`

Hinweis für Bernd, wenn passend: Belege für das Nebengewerbe aufheben (Foto genügt), sie zählen bei der Einnahmen-Überschuss-Rechnung.
