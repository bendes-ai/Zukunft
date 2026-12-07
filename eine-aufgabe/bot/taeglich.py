#!/usr/bin/env python3
"""Täglicher Frage-Bot von „Eine Aufgabe“ (nur Standardbibliothek, Python 3.8+).

Liest nur ~/projekte: letzte STATUS-Zeile je Projekt, Commits und geänderte Dateien der letzten
30 Stunden; höchstens 12 Zeilen, zum Schluss genau eine Frage. Eine Antwort wird nur an
bot/tagebuch.md angehängt (Datum, Projektstand, Antwort). Kein Senden, kein Token, kein Netz.
Nie geöffnet oder genannt: .env-, Token-, Secret-, Credential- und Schlüsseldateien.
node_modules und .git bleiben zu, Commits kommen nur über „git log“. 8:00 und Telegram: n8n.

  python3 taeglich.py                    Testlauf ohne Token: Nachricht auf der Konsole
  python3 taeglich.py --json             für n8n: Nachricht und Stand als JSON
  python3 taeglich.py --antwort "Satz"   Antwort von Hand ins Tagebuch
  python3 taeglich.py --antwort-b64 B64 [--stand-b64 B64]   für n8n, Base64-kodiert
"""

import argparse
import base64
import binascii
import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

PROJEKTE = Path.home() / "projekte"
TAGEBUCH = Path(__file__).resolve().parent / "tagebuch.md"
STUNDEN, MAX_ZEILEN, MAX_ZEICHEN = 30, 12, 180
FRAGE = "Was willst du heute weitermachen? Antworte mit einem Satz."
KEIN_STATUS = "keine STATUS.md"

SKIP_ORDNER = {".git", "node_modules", "__pycache__", ".venv", "venv"}
GEHEIM_WOERTER = ("token", "credential", "secret", "passwor", "apikey", "api_key", "api-key")
GEHEIM_ENDUNGEN = (".pem", ".key", ".p12", ".pfx", ".env")
GEHEIM_ANFAENGE = (".env.", "id_rsa", "id_ed25519", "id_ecdsa")
GEHEIM_NAMEN = {".env", ".netrc", ".npmrc", ".pypirc"}
WOCHENTAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


def ist_geheim(name):
    """True für Dateien, die nie geöffnet und nie genannt werden."""
    n = name.lower()
    return (n in GEHEIM_NAMEN or n.startswith(GEHEIM_ANFAENGE) or n.endswith(GEHEIM_ENDUNGEN)
            or any(w in n for w in GEHEIM_WOERTER))


def pfad_erlaubt(relpfad):
    teile = Path(relpfad).parts
    return bool(teile) and not any(t in SKIP_ORDNER for t in teile[:-1]) and not ist_geheim(teile[-1])


def anzahl(n, einzahl, mehrzahl):
    return "%d %s" % (n, einzahl if n == 1 else mehrzahl)


def kurz(text, laenge=MAX_ZEICHEN):
    """Eine Zeile, ohne Fragezeichen (die Nachricht hat genau eine Frage), gekürzt."""
    text = " ".join(str(text).split()).replace("?", "")
    return text if len(text) <= laenge else text[: laenge - 1].rstrip() + "…"


def dateien(projekt, max_dateien=20000):
    """Alle erlaubten Dateien als (relpfad, mtime). Folgt keinen Links, öffnet nichts."""
    gesehen = 0
    for wurzel, ordner, namen in os.walk(projekt, followlinks=False):
        ordner[:] = sorted(o for o in ordner if o not in SKIP_ORDNER)
        for name in sorted(namen):
            if ist_geheim(name):
                continue
            pfad = Path(wurzel) / name
            try:
                mtime = pfad.lstat().st_mtime
            except OSError:
                continue
            gesehen += 1
            if gesehen > max_dateien:
                return
            yield pfad.relative_to(projekt).as_posix(), mtime


def letzte_status_zeile(projekt, alle):
    """Letzte inhaltliche Zeile der flachsten (bei Gleichstand: neuesten) STATUS.md."""
    kandidaten = sorted((len(Path(r).parts), -m, r) for r, m in alle
                        if Path(r).name == "STATUS.md" and len(Path(r).parts) <= 4)
    if not kandidaten:
        return KEIN_STATUS
    try:
        with open(projekt / kandidaten[0][2], encoding="utf-8", errors="replace") as f:
            zeilen = f.read(1_000_000).splitlines()
    except OSError:
        return "STATUS.md nicht lesbar"
    for zeile in reversed(zeilen):
        z = zeile.strip()
        if not z or re.fullmatch(r"\|?[\s:|-]+\|?", z):
            continue
        if z.startswith("|"):
            z = " · ".join(t.strip() for t in z.strip("|").split("|") if t.strip())
        return z.replace("`", "")
    return "STATUS.md ist leer"


def git_aenderungen(projekt, seit):
    """(Anzahl Commits oder None ohne Git, Dateinamen) über „git log“."""
    if not (projekt / ".git").exists():
        return None, []
    befehl = ["git", "-c", "core.quotePath=false", "-c", "core.fsmonitor=false", "-C", str(projekt),
              "log", "--since=" + seit.isoformat(timespec="seconds"), "--no-color",
              "--pretty=format:@@%h", "--name-only"]
    umgebung = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_PAGER="cat")
    try:
        lauf = subprocess.run(befehl, capture_output=True, text=True, timeout=15, env=umgebung)
    except (OSError, subprocess.SubprocessError):
        lauf = None
    if lauf is None or lauf.returncode != 0:
        return 0, []
    commits, namen = 0, []
    for zeile in lauf.stdout.splitlines():
        z = zeile.strip()
        if z.startswith("@@"):
            commits += 1
        elif z and pfad_erlaubt(z) and z not in namen:
            namen.append(z)
    return commits, namen


def projekt_stand(projekt, seit):
    commits, namen = git_aenderungen(projekt, seit)
    alle = list(dateien(projekt))
    neu = sorted((r for r, m in alle if m >= seit.timestamp()), key=str.lower)
    geaendert = list(dict.fromkeys(namen + neu))
    status = letzte_status_zeile(projekt, alle)
    rang = 0 if (commits or geaendert) else 1 if status != KEIN_STATUS else 2
    return {"name": projekt.name, "status": status, "commits": commits,
            "dateien": geaendert, "rang": rang}


def sammeln(ordner, jetzt):
    if not ordner.is_dir():
        return []
    seit = jetzt - dt.timedelta(hours=STUNDEN)
    projekte = [p for p in ordner.iterdir() if p.is_dir() and not p.is_symlink()
                and not p.name.startswith(".") and p.name not in SKIP_ORDNER]
    # Aktive Projekte zuerst, dann Projekte mit STATUS.md, dann der Rest.
    return sorted((projekt_stand(p, seit) for p in projekte),
                  key=lambda s: (s["rang"], s["name"].lower()))


def projekt_zeile(s):
    c, d = s["commits"], s["dateien"]
    teile = ["Status: " + s["status"],
             "kein Git" if c is None else anzahl(c, "Commit", "Commits")]
    if d:
        rest = " +%d" % (len(d) - 3) if len(d) > 3 else ""
        teile.append("%s: %s%s" % (anzahl(len(d), "Datei", "Dateien"),
                                   ", ".join(Path(x).name for x in d[:3]), rest))
    else:
        teile.append("keine Datei geändert")
    return kurz("• %s: %s" % (s["name"], " | ".join(teile)))


def nachricht(staende, jetzt, ordner):
    zeilen = ["Guten Morgen. Stand %s %s, letzte %d Stunden:" % (
        WOCHENTAGE[jetzt.weekday()], jetzt.strftime("%d.%m.%Y, %H:%M"), STUNDEN)]
    platz = MAX_ZEILEN - 2  # Kopfzeile und Frage
    einzeln = [s for s in staende if s["rang"] < 2]
    ruhig = [s["name"] for s in staende if s["rang"] == 2]
    if not staende:
        zeilen.append(kurz("Keine Projekte gefunden in %s." % ordner))
    elif len(einzeln) + (1 if ruhig else 0) <= platz:
        zeilen += [projekt_zeile(s) for s in einzeln]
        if ruhig:
            zeilen.append(kurz("• Ohne STATUS.md und ohne Änderung: " + ", ".join(ruhig)))
    else:
        zeilen += [projekt_zeile(s) for s in einzeln[: platz - 1]]
        rest = [s["name"] for s in einzeln[platz - 1:]] + ruhig
        zeilen.append(kurz("• Außerdem %s: %s" % (anzahl(len(rest), "Projekt", "Projekte"),
                                                  ", ".join(rest))))
    zeilen.append(FRAGE)
    assert len(zeilen) <= MAX_ZEILEN and "\n".join(zeilen).count("?") == 1
    return "\n".join(zeilen)


def kurzstand(staende):
    """Eine Zeile Projektstand für das Tagebuch."""
    teile = ["%s: %s, %s" % (s["name"], anzahl(s["commits"] or 0, "Commit", "Commits"),
                             anzahl(len(s["dateien"]), "Datei", "Dateien"))
             for s in staende if s["rang"] == 0]
    ruhig = sum(1 for s in staende if s["rang"] > 0)
    teile += ["%d ohne Änderung" % ruhig] if ruhig else []
    return kurz("; ".join(teile), 300) or "keine Projekte"


def b64_text(wert, feld):
    wert = (wert or "").strip()
    try:
        if len(wert) > 8000 or not re.fullmatch(r"[A-Za-z0-9+/=]*", wert):
            raise ValueError
        return base64.b64decode(wert, validate=True).decode("utf-8", errors="replace")
    except (binascii.Error, ValueError):
        sys.exit("Fehler: %s ist kein gültiges Base64. Es wird nichts geschrieben." % feld)


def ins_tagebuch(antwort, stand, jetzt):
    """Hängt genau einen Eintrag an. Ohne Antwort passiert nichts."""
    antwort = " ".join(antwort.split())[:500]
    if not antwort:
        print("Keine Antwort. Es wird nichts geschrieben.")
        return False
    neu = not TAGEBUCH.exists()
    with open(TAGEBUCH, "a", encoding="utf-8") as f:
        if neu:
            f.write("# Tagebuch – Eine Aufgabe\n\nEin Eintrag pro Antwort. Es wird nur angehängt.\n")
        f.write("\n## %s\n- Projektstand: %s\n- Antwort: %s\n"
                % (jetzt.strftime("%Y-%m-%d %H:%M"), " ".join(stand.split())[:300], antwort))
    print("Ins Tagebuch geschrieben: %s" % TAGEBUCH)
    return True


def main(argv=None):
    p = argparse.ArgumentParser(description="Täglicher Frage-Bot (liest nur ~/projekte).")
    p.add_argument("--json", action="store_true", help="Ausgabe als JSON für n8n")
    p.add_argument("--antwort", help="Antwort als Text ins Tagebuch schreiben")
    p.add_argument("--antwort-b64", help="Antwort Base64-kodiert (für n8n)")
    p.add_argument("--stand-b64", help="Projektstand Base64-kodiert (für n8n)")
    p.add_argument("--ordner", type=Path, default=PROJEKTE, help="nur zum Testen")
    args = p.parse_args(argv)
    jetzt = dt.datetime.now().astimezone()
    ordner = args.ordner.expanduser()

    if args.antwort is not None or args.antwort_b64 is not None:
        antwort = args.antwort if args.antwort is not None else b64_text(args.antwort_b64, "Antwort")
        stand = (b64_text(args.stand_b64, "Stand") if args.stand_b64
                 else kurzstand(sammeln(ordner, jetzt)))
        ins_tagebuch(antwort, stand, jetzt)
        return 0

    staende = sammeln(ordner, jetzt)
    text, stand = nachricht(staende, jetzt, ordner), kurzstand(staende)
    b64 = base64.b64encode(stand.encode("utf-8")).decode("ascii")
    print(json.dumps({"nachricht": text, "stand": stand, "stand_b64": b64}, ensure_ascii=False)
          if args.json else text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
