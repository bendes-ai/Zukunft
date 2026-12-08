---
name: lead
description: Interessenten und Kunden verwalten (Mini-CRM), Nachfassen planen und Antworten entwerfen. Nutzen, wenn Bernd von einer Person erzählt, die Interesse hat, oder fragt, wem er antworten soll.
---

# Lead

Werkzeug: `python3 werkzeuge/assistent.py lead …`

- Neu: `lead neu "<Name>" [--kontakt <@handle oder E-Mail>] [--quelle <Instagram|E-Mail|Fiverr|…>] [--notiz "<worum es geht>"] [--nachfassen <Datum>]` (ohne Datum: in 2 Tagen)
- Status ändern: `lead status <Nummer> <neu|kontaktiert|angebot|gewonnen|verloren> [--notiz "<was passiert ist>"] [--nachfassen <Datum>]`
- Übersicht: `lead liste` · Heute fällig: `lead faellig`

Wenn Bernd fragt, was er schreiben soll: Entwirf eine kurze, persönliche Nachricht (3 bis 5 Sätze, kein Verkaufsdruck, eine klare Frage am Ende). Du **verschickst nichts**, Bernd kopiert den Text selbst.

Datenschutz: nur Name, Kontaktweg und das Nötigste speichern. Keine Adressen, Geburtsdaten oder Zahlungsdaten.
