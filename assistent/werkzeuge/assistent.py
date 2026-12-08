#!/usr/bin/env python3
"""Datenwerkzeug für den persönlichen Assistenten.

Speichert Aufgaben, Notizen, Ausgaben, Leads und Content-Ideen als CSV-Dateien
im Ordner ``daten/`` und erstellt daraus das Morgen-Briefing und den
Wochenrückblick. Nur Python-Standardbibliothek, damit es überall läuft.

Beispiele:
    python3 werkzeuge/assistent.py aufgabe neu "Lead-Magnet entwerfen" --faellig 2026-12-12
    python3 werkzeuge/assistent.py ausgabe neu 12,99 "Canva" --kategorie Werkzeuge --abo
    python3 werkzeuge/assistent.py lead neu "Anna Muster" --quelle Instagram --nachfassen 2026-12-10
    python3 werkzeuge/assistent.py briefing
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

DATEN = Path(os.environ.get("ASSISTENT_DATEN", Path(__file__).resolve().parent.parent / "daten"))

TABELLEN = {
    "aufgaben": ["id", "erstellt", "text", "faellig", "status", "erledigt_am"],
    "notizen": ["id", "erstellt", "text", "tags"],
    "ausgaben": ["id", "datum", "betrag", "beschreibung", "kategorie", "abo"],
    "leads": ["id", "erstellt", "name", "kontakt", "quelle", "status", "nachfassen", "notiz"],
    "ideen": ["id", "erstellt", "text", "kanal", "status"],
}

LEAD_STATUS = ["neu", "kontaktiert", "angebot", "gewonnen", "verloren"]
IDEEN_STATUS = ["idee", "skript", "produziert", "veroeffentlicht", "verworfen"]


class Fehler(Exception):
    """Fehler, der dem Nutzer verständlich angezeigt wird."""


# ---------------------------------------------------------------- Ablage


def _pfad(tabelle: str) -> Path:
    return DATEN / f"{tabelle}.csv"


def lesen(tabelle: str) -> list[dict]:
    pfad = _pfad(tabelle)
    if not pfad.exists():
        return []
    with pfad.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def schreiben(tabelle: str, zeilen: list[dict]) -> None:
    DATEN.mkdir(parents=True, exist_ok=True)
    pfad = _pfad(tabelle)
    tmp = pfad.with_suffix(".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=TABELLEN[tabelle])
        w.writeheader()
        for z in zeilen:
            w.writerow({k: z.get(k, "") for k in TABELLEN[tabelle]})
    tmp.replace(pfad)


def anhaengen(tabelle: str, zeile: dict) -> dict:
    zeilen = lesen(tabelle)
    zeile = {"id": str(max((int(z["id"]) for z in zeilen), default=0) + 1), **zeile}
    zeilen.append(zeile)
    schreiben(tabelle, zeilen)
    return zeile


def finden(zeilen: list[dict], id_: int) -> dict:
    for z in zeilen:
        if z["id"] == str(id_):
            return z
    raise Fehler(f"Kein Eintrag mit Nummer {id_} gefunden.")


def einstellungen() -> dict:
    pfad = DATEN / "einstellungen.json"
    if pfad.exists():
        return json.loads(pfad.read_text(encoding="utf-8"))
    return {}


def einstellungen_speichern(daten: dict) -> None:
    DATEN.mkdir(parents=True, exist_ok=True)
    (DATEN / "einstellungen.json").write_text(json.dumps(daten, indent=2, ensure_ascii=False), encoding="utf-8")


# ---------------------------------------------------------------- Hilfen


def heute() -> date:
    wert = os.environ.get("ASSISTENT_HEUTE")
    return date.fromisoformat(wert) if wert else date.today()


def datum(wert: str | None) -> str:
    """Akzeptiert JJJJ-MM-TT, TT.MM.JJJJ, TT.MM., heute, morgen, übermorgen."""
    if not wert:
        return ""
    w = wert.strip().lower()
    relativ = {"heute": 0, "morgen": 1, "übermorgen": 2, "uebermorgen": 2}
    if w in relativ:
        return (heute() + timedelta(days=relativ[w])).isoformat()
    for fmt in ("%Y-%m-%d", "%d.%m.%Y", "%d.%m.%y"):
        try:
            return datetime.strptime(w, fmt).date().isoformat()
        except ValueError:
            pass
    if w.count(".") in (1, 2) and w.rstrip(".").replace(".", "").isdigit():
        tag, monat = w.rstrip(".").split(".")[:2]
        d = date(heute().year, int(monat), int(tag))
        if d < heute():
            d = date(d.year + 1, d.month, d.day)
        return d.isoformat()
    raise Fehler(f"Datum nicht erkannt: {wert!r}. Bitte z. B. 2026-12-24 oder 24.12.2026.")


def betrag(wert: str) -> Decimal:
    """Akzeptiert 12,50 / 12.50 / 1.234,56 / 12,50 €."""
    w = wert.replace("€", "").replace("EUR", "").strip()
    if "," in w:
        w = w.replace(".", "").replace(",", ".")
    try:
        b = Decimal(w).quantize(Decimal("0.01"))
    except InvalidOperation:
        raise Fehler(f"Betrag nicht erkannt: {wert!r}.") from None
    if b <= 0:
        raise Fehler("Der Betrag muss größer als 0 sein.")
    return b


def euro(b: Decimal) -> str:
    s = f"{b:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{s} €"


def anzeigen_datum(iso: str) -> str:
    return date.fromisoformat(iso).strftime("%d.%m.%Y") if iso else ""


# ---------------------------------------------------------------- Aufgaben


def aufgabe_neu(text: str, faellig: str | None) -> str:
    z = anhaengen("aufgaben", {"erstellt": heute().isoformat(), "text": text, "faellig": datum(faellig), "status": "offen"})
    zusatz = f", fällig {anzeigen_datum(z['faellig'])}" if z["faellig"] else ""
    return f"Aufgabe {z['id']} angelegt: {text}{zusatz}"


def offene_aufgaben() -> list[dict]:
    offen = [z for z in lesen("aufgaben") if z["status"] == "offen"]
    return sorted(offen, key=lambda z: (z["faellig"] or "9999", int(z["id"])))


def _aufgabe_zeile(z: dict) -> str:
    f = ""
    if z["faellig"]:
        f = f" (fällig {anzeigen_datum(z['faellig'])}"
        f += ", überfällig)" if z["faellig"] < heute().isoformat() else ")"
    return f"[{z['id']}] {z['text']}{f}"


def aufgabe_liste(alle: bool) -> str:
    zeilen = lesen("aufgaben") if alle else offene_aufgaben()
    if not zeilen:
        return "Keine offenen Aufgaben."
    return "\n".join(_aufgabe_zeile(z) + ("" if z["status"] == "offen" else " ✓") for z in zeilen)


def aufgabe_erledigt(id_: int) -> str:
    zeilen = lesen("aufgaben")
    z = finden(zeilen, id_)
    z["status"], z["erledigt_am"] = "erledigt", heute().isoformat()
    schreiben("aufgaben", zeilen)
    return f"Erledigt: {z['text']}"


# ---------------------------------------------------------------- Notizen


def notiz_neu(text: str, tags: str | None) -> str:
    z = anhaengen("notizen", {"erstellt": heute().isoformat(), "text": text, "tags": tags or ""})
    return f"Notiz {z['id']} gespeichert."


def notiz_suche(begriff: str) -> str:
    b = begriff.lower()
    treffer = [z for z in lesen("notizen") if b in z["text"].lower() or b in z["tags"].lower()]
    if not treffer:
        return f"Keine Notiz zu „{begriff}“ gefunden."
    return "\n".join(f"[{z['id']}] {anzeigen_datum(z['erstellt'])}: {z['text']}" for z in treffer[-20:])


# ---------------------------------------------------------------- Ausgaben


def ausgabe_neu(wert: str, beschreibung: str, kategorie: str | None, tag: str | None, abo: bool) -> str:
    b = betrag(wert)
    z = anhaengen("ausgaben", {
        "datum": datum(tag) or heute().isoformat(), "betrag": str(b), "beschreibung": beschreibung,
        "kategorie": kategorie or "Sonstiges", "abo": "ja" if abo else "",
    })
    return f"Ausgabe {z['id']} erfasst: {euro(b)} für {beschreibung} ({z['kategorie']})" + (", als Abo markiert" if abo else "")


def _monatsausgaben(monat: str) -> list[dict]:
    return [z for z in lesen("ausgaben") if z["datum"].startswith(monat)]


def ausgabe_monat(monat: str | None) -> str:
    monat = monat or heute().strftime("%Y-%m")
    zeilen = _monatsausgaben(monat)
    if not zeilen:
        return f"Keine Ausgaben im {monat}."
    summe = sum(Decimal(z["betrag"]) for z in zeilen)
    je_kat: dict[str, Decimal] = {}
    for z in zeilen:
        je_kat[z["kategorie"]] = je_kat.get(z["kategorie"], Decimal(0)) + Decimal(z["betrag"])
    teile = [f"Ausgaben {monat}: {euro(summe)}"]
    budget = einstellungen().get("budget")
    if budget:
        rest = Decimal(budget) - summe
        teile.append(f"Budget {euro(Decimal(budget))}, " + (f"noch {euro(rest)} übrig" if rest >= 0 else f"um {euro(-rest)} überschritten"))
    for k, v in sorted(je_kat.items(), key=lambda kv: -kv[1]):
        teile.append(f"- {k}: {euro(v)} ({v / summe * 100:.0f} %)")
    return "\n".join(teile)


def ausgabe_abos() -> str:
    abos: dict[str, dict] = {}
    for z in lesen("ausgaben"):
        if z["abo"] == "ja":
            abos[z["beschreibung"].lower()] = z
    if not abos:
        return "Keine Abos erfasst. Abos mit --abo markieren."
    summe = sum(Decimal(z["betrag"]) for z in abos.values())
    zeilen = [f"- {z['beschreibung']}: {euro(Decimal(z['betrag']))} (zuletzt {anzeigen_datum(z['datum'])})" for z in abos.values()]
    return f"Laufende Abos, zusammen {euro(summe)} im Monat:\n" + "\n".join(zeilen) + "\nFrage dich bei jedem: Habe ich es im letzten Monat wirklich genutzt?"


def budget_setzen(wert: str) -> str:
    e = einstellungen()
    e["budget"] = str(betrag(wert))
    einstellungen_speichern(e)
    return f"Monatsbudget auf {euro(Decimal(e['budget']))} gesetzt."


# ---------------------------------------------------------------- Leads


def lead_neu(name: str, kontakt: str | None, quelle: str | None, notiz: str | None, nachfassen: str | None) -> str:
    nf = datum(nachfassen) or (heute() + timedelta(days=2)).isoformat()
    z = anhaengen("leads", {
        "erstellt": heute().isoformat(), "name": name, "kontakt": kontakt or "", "quelle": quelle or "",
        "status": "neu", "nachfassen": nf, "notiz": notiz or "",
    })
    return f"Lead {z['id']} angelegt: {name}, nachfassen am {anzeigen_datum(nf)}"


def _lead_zeile(z: dict) -> str:
    teile = [f"[{z['id']}] {z['name']} – {z['status']}"]
    if z["quelle"]:
        teile.append(f"über {z['quelle']}")
    if z["nachfassen"] and z["status"] not in ("gewonnen", "verloren"):
        teile.append(f"nachfassen {anzeigen_datum(z['nachfassen'])}")
    if z["notiz"]:
        teile.append(z["notiz"])
    return ", ".join(teile)


def lead_liste() -> str:
    zeilen = lesen("leads")
    if not zeilen:
        return "Noch keine Leads."
    trichter = {s: sum(1 for z in zeilen if z["status"] == s) for s in LEAD_STATUS}
    kopf = "Trichter: " + ", ".join(f"{s} {n}" for s, n in trichter.items())
    aktiv = [z for z in zeilen if z["status"] not in ("gewonnen", "verloren")]
    return kopf + ("\n" + "\n".join(_lead_zeile(z) for z in aktiv) if aktiv else "")


def lead_status(id_: int, status: str, notiz: str | None, nachfassen: str | None) -> str:
    if status not in LEAD_STATUS:
        raise Fehler(f"Status muss einer von {', '.join(LEAD_STATUS)} sein.")
    zeilen = lesen("leads")
    z = finden(zeilen, id_)
    z["status"] = status
    if notiz:
        z["notiz"] = (z["notiz"] + " | " if z["notiz"] else "") + f"{anzeigen_datum(heute().isoformat())}: {notiz}"
    if nachfassen:
        z["nachfassen"] = datum(nachfassen)
    elif status in ("kontaktiert", "angebot"):
        z["nachfassen"] = (heute() + timedelta(days=3)).isoformat()
    schreiben("leads", zeilen)
    return f"Lead {z['name']}: jetzt „{status}“" + (f", nachfassen am {anzeigen_datum(z['nachfassen'])}" if status not in ("gewonnen", "verloren") else "")


def leads_faellig() -> list[dict]:
    h = heute().isoformat()
    return [z for z in lesen("leads") if z["status"] not in ("gewonnen", "verloren") and z["nachfassen"] and z["nachfassen"] <= h]


# ---------------------------------------------------------------- Content-Ideen


def idee_neu(text: str, kanal: str | None) -> str:
    z = anhaengen("ideen", {"erstellt": heute().isoformat(), "text": text, "kanal": kanal or "", "status": "idee"})
    return f"Idee {z['id']} gespeichert: {text}"


def idee_liste(status: str | None) -> str:
    zeilen = [z for z in lesen("ideen") if (z["status"] == status if status else z["status"] not in ("veroeffentlicht", "verworfen"))]
    if not zeilen:
        return "Keine passenden Ideen."
    return "\n".join(f"[{z['id']}] {z['text']} ({z['status']}{', ' + z['kanal'] if z['kanal'] else ''})" for z in zeilen)


def idee_status(id_: int, status: str) -> str:
    if status not in IDEEN_STATUS:
        raise Fehler(f"Status muss einer von {', '.join(IDEEN_STATUS)} sein.")
    zeilen = lesen("ideen")
    z = finden(zeilen, id_)
    z["status"] = status
    schreiben("ideen", zeilen)
    return f"Idee {id_}: jetzt „{status}“"


# ---------------------------------------------------------------- Berichte


def briefing() -> str:
    h = heute()
    teile = [f"Guten Morgen! Briefing für {h.strftime('%d.%m.%Y')}"]
    offen = offene_aufgaben()
    heute_faellig = [z for z in offen if z["faellig"] and z["faellig"] <= h.isoformat()]
    teile.append("\nAufgaben fällig oder überfällig:" if heute_faellig else "\nHeute ist keine Aufgabe fällig.")
    teile += [_aufgabe_zeile(z) for z in heute_faellig]
    rest = [z for z in offen if z not in heute_faellig][:3]
    if rest:
        teile.append("Als Nächstes:")
        teile += [_aufgabe_zeile(z) for z in rest]
    faellig = leads_faellig()
    if faellig:
        teile.append("\nHeute nachfassen:")
        teile += [_lead_zeile(z) for z in faellig]
    ideen = [z for z in lesen("ideen") if z["status"] in ("idee", "skript")][:3]
    if ideen:
        teile.append("\nContent in Arbeit:")
        teile += [f"[{z['id']}] {z['text']} ({z['status']})" for z in ideen]
    monat = _monatsausgaben(h.strftime("%Y-%m"))
    if monat:
        summe = sum(Decimal(z["betrag"]) for z in monat)
        budget = einstellungen().get("budget")
        zeile = f"\nAusgaben diesen Monat: {euro(summe)}"
        if budget:
            zeile += f" von {euro(Decimal(budget))} Budget"
        teile.append(zeile)
    return "\n".join(teile)


def wochenrueckblick() -> str:
    h = heute()
    start = (h - timedelta(days=7)).isoformat()
    erledigt = [z for z in lesen("aufgaben") if z["status"] == "erledigt" and z["erledigt_am"] > start]
    neue_leads = [z for z in lesen("leads") if z["erstellt"] > start]
    gewonnen = [z for z in lesen("leads") if z["status"] == "gewonnen"]
    veroeff = [z for z in lesen("ideen") if z["status"] == "veroeffentlicht"]
    ausgaben = [z for z in lesen("ausgaben") if z["datum"] > start]
    summe = sum((Decimal(z["betrag"]) for z in ausgaben), Decimal(0))
    teile = [
        f"Wochenrückblick bis {h.strftime('%d.%m.%Y')}",
        f"- Erledigte Aufgaben: {len(erledigt)}",
        f"- Neue Leads: {len(neue_leads)} (gewonnen insgesamt: {len(gewonnen)})",
        f"- Veröffentlichte Beiträge insgesamt: {len(veroeff)}",
        f"- Ausgaben der letzten 7 Tage: {euro(summe)}",
        f"- Offene Aufgaben: {len(offene_aufgaben())}",
    ]
    return "\n".join(teile)


# ---------------------------------------------------------------- Kommandozeile


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="assistent", description="Datenwerkzeug des persönlichen Assistenten")
    sub = p.add_subparsers(dest="bereich", required=True)

    a = sub.add_parser("aufgabe").add_subparsers(dest="aktion", required=True)
    x = a.add_parser("neu"); x.add_argument("text"); x.add_argument("--faellig")
    x = a.add_parser("liste"); x.add_argument("--alle", action="store_true")
    x = a.add_parser("erledigt"); x.add_argument("id", type=int)

    n = sub.add_parser("notiz").add_subparsers(dest="aktion", required=True)
    x = n.add_parser("neu"); x.add_argument("text"); x.add_argument("--tags")
    x = n.add_parser("suche"); x.add_argument("begriff")

    au = sub.add_parser("ausgabe").add_subparsers(dest="aktion", required=True)
    x = au.add_parser("neu"); x.add_argument("betrag"); x.add_argument("beschreibung")
    x.add_argument("--kategorie"); x.add_argument("--datum"); x.add_argument("--abo", action="store_true")
    x = au.add_parser("monat"); x.add_argument("monat", nargs="?")
    au.add_parser("abos")
    x = au.add_parser("budget"); x.add_argument("betrag")

    le = sub.add_parser("lead").add_subparsers(dest="aktion", required=True)
    x = le.add_parser("neu"); x.add_argument("name"); x.add_argument("--kontakt"); x.add_argument("--quelle")
    x.add_argument("--notiz"); x.add_argument("--nachfassen")
    le.add_parser("liste")
    x = le.add_parser("status"); x.add_argument("id", type=int); x.add_argument("status")
    x.add_argument("--notiz"); x.add_argument("--nachfassen")
    le.add_parser("faellig")

    i = sub.add_parser("idee").add_subparsers(dest="aktion", required=True)
    x = i.add_parser("neu"); x.add_argument("text"); x.add_argument("--kanal")
    x = i.add_parser("liste"); x.add_argument("--status")
    x = i.add_parser("status"); x.add_argument("id", type=int); x.add_argument("status")

    sub.add_parser("briefing")
    sub.add_parser("woche")
    return p


def ausfuehren(argv: list[str]) -> str:
    a = parser().parse_args(argv)
    b, akt = a.bereich, getattr(a, "aktion", None)
    if b == "aufgabe":
        return {"neu": lambda: aufgabe_neu(a.text, a.faellig), "liste": lambda: aufgabe_liste(a.alle),
                "erledigt": lambda: aufgabe_erledigt(a.id)}[akt]()
    if b == "notiz":
        return notiz_neu(a.text, a.tags) if akt == "neu" else notiz_suche(a.begriff)
    if b == "ausgabe":
        return {"neu": lambda: ausgabe_neu(a.betrag, a.beschreibung, a.kategorie, a.datum, a.abo),
                "monat": lambda: ausgabe_monat(a.monat), "abos": ausgabe_abos,
                "budget": lambda: budget_setzen(a.betrag)}[akt]()
    if b == "lead":
        if akt == "faellig":
            f = leads_faellig()
            return "\n".join(_lead_zeile(z) for z in f) if f else "Heute ist kein Nachfassen fällig."
        return {"neu": lambda: lead_neu(a.name, a.kontakt, a.quelle, a.notiz, a.nachfassen), "liste": lead_liste,
                "status": lambda: lead_status(a.id, a.status, a.notiz, a.nachfassen)}[akt]()
    if b == "idee":
        return {"neu": lambda: idee_neu(a.text, a.kanal), "liste": lambda: idee_liste(a.status),
                "status": lambda: idee_status(a.id, a.status)}[akt]()
    if b == "briefing":
        return briefing()
    return wochenrueckblick()


def main() -> int:
    try:
        print(ausfuehren(sys.argv[1:]))
    except Fehler as e:
        print(f"Fehler: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
