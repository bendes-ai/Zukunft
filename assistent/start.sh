#!/usr/bin/env bash
# Startet den persönlichen Assistenten mit Telegram-Anbindung.
# Voraussetzung: Einrichtung laut README.md (Bun, Telegram-Plugin, Bot-Token, Kopplung).
set -euo pipefail
cd "$(dirname "$0")"
exec claude --add-dir ../plan --channels plugin:telegram@claude-plugins-official "$@"
