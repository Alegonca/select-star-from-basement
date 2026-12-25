#!/bin/sh
# Launcher for Linux, macOS and the Steam Deck. A Steam shortcut does not read .bashrc,
# so the usual home of uv is added to PATH here.
PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
cd "$(dirname "$0")" || exit 1
if ! command -v uv >/dev/null 2>&1; then
    echo "uv is not installed. See https://docs.astral.sh/uv/ and then run this again."
    printf "Press ENTER to close. "; read -r _
    exit 1
fi
if [ "$#" -gt 0 ]; then
    exec uv run play.py "$@"
fi
uv run adventure.py
status=$?
if [ "$status" -ne 0 ]; then
    printf "The game stopped with an error (%s). Press ENTER to close. " "$status"; read -r _
fi
exit "$status"
