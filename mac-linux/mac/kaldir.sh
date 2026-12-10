#!/bin/bash
# Alışkanlık Defteri'ni Mac'ten kaldirir.
KIMLIK="io.github.mehlikaceylinaydogan.aliskanlikdefteri"
pkill -x AliskanlikDefteri 2>/dev/null || true
rm -rf "$HOME/Applications/Alışkanlık Defteri.app" "$HOME/Library/LaunchAgents/$KIMLIK.plist"
defaults delete "$KIMLIK" 2>/dev/null || true
echo "Kaldirildi."
