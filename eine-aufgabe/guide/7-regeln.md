# 7 Regeln, bevor dein KI-Bot eine Mail verschickt

Ein KI-Bot ist schnell. Genau deshalb braucht er Grenzen, bevor er etwas in deinem Namen tut.
Diese sieben Regeln passen auf einen Zettel. Jede hat einen Satz und ein Beispiel, wie es schiefgeht.

## 1. Eine Aufgabe

Dein Bot bekommt genau eine Aufgabe, und erst wenn sie zuverlässig läuft, kommt die nächste dazu.

**Negativbeispiel:** Der Bot soll gleichzeitig Mails beantworten, Termine legen und Rechnungen sortieren, und am Ende weißt du nicht mehr, welcher Teil den Fehler gemacht hat.

## 2. Ein Eingang: Telegram, nicht WhatsApp

Alles, was der Bot tun soll, kommt über einen einzigen Eingang, und dafür nimmst du Telegram, weil es dort einen offiziellen, kostenlosen Weg für eigene Bots gibt.

**Negativbeispiel:** Aufträge kommen mal per WhatsApp über eine inoffizielle Bastellösung, mal per Mail, mal per SMS, und der Bot reagiert auf eine weitergeleitete Nachricht von jemand anderem.

## 3. Das Modell schreibt nur einen Entwurf

Das Sprachmodell formuliert einen Entwurf oder eine Liste, aber es verschickt, bucht und löscht nichts selbst.

**Negativbeispiel:** Du bittest um „eine kurze Absage an Herrn Müller“, und das Modell schickt sie sofort ab, an den falschen Müller.

## 4. Freigabe vor Mail, Kalender, Löschen und Zahlung

Bevor eine Mail rausgeht, ein Termin entsteht, etwas gelöscht oder bezahlt wird, fragt der Bot dich und wartet auf ein ausdrückliches JA.

**Negativbeispiel:** Der Bot „räumt dein Postfach auf“ und löscht 300 Mails, darunter die Kündigungsbestätigung, die du noch brauchst.

## 5. Ausgabenlimit und Log

Der Bot hat ein festes Ausgabenlimit beim Modellanbieter und schreibt jeden Schritt in ein Log, das du lesen kannst.

**Negativbeispiel:** Eine Schleife ruft das Modell die ganze Nacht auf, und du siehst es erst an der Rechnung, ohne nachvollziehen zu können, was passiert ist.

## 6. Kein Bankzugriff, keine Kundenmail ohne OK, kein Instagram-Passwort, kein Geldversprechen

Der Bot bekommt keinen Zugang zu deinem Bankkonto, schreibt keinem Kunden ohne dein OK, kennt kein Instagram-Passwort und verspricht niemandem Geld.

**Negativbeispiel:** Ein Tool will dein Instagram-Passwort „für die Automatisierung“, und der Bot verspricht Interessenten ein festes Monatseinkommen.

## 7. Ein Knoten nach dem anderen

Du baust den Ablauf Schritt für Schritt und testest jeden Knoten einzeln, bevor du den nächsten anschließt.

**Negativbeispiel:** Du importierst einen fertigen Workflow mit zwanzig Knoten, schaltest ihn sofort scharf und suchst dann stundenlang, warum er an Kunden schreibt.

---

## Wichtig

Das hier ist eine Arbeitsanleitung. Sie ist keine Rechtsberatung, keine Steuerberatung und keine Zusage, dass du damit etwas verdienst.

Stand: 8. Dezember 2026
