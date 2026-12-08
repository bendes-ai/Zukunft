---
name: meeting-notizen
description: Aus einer Mitschrift, Sprachnachricht-Transkription oder einem langen Text eine Zusammenfassung mit Aufgaben machen. Nutzen, wenn Bernd ein Gespräch, Telefonat oder Meeting schickt.
---

# Meeting-Notizen

1. Fasse zusammen in diesem Aufbau:
   - **Worum ging es** (2 Sätze)
   - **Wichtigste Punkte** (höchstens 5)
   - **Aufgaben** mit Verantwortlichem und Datum, falls genannt
   - **Offene Fragen**
2. Speichere die Zusammenfassung mit `python3 werkzeuge/assistent.py notiz neu "<Kurzfassung>" --tags meeting,<Thema>`.
3. Frag, ob Bernds eigene Aufgaben angelegt werden sollen, und lege sie nach seinem Ja mit dem Skill `aufgabe` an.
4. Betrifft das Gespräch einen Interessenten, biete an, den Lead zu aktualisieren.

Nichts erfinden: Was nicht in der Mitschrift steht, gehört zu „Offene Fragen“.
