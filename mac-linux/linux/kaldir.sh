#!/bin/bash
# Alışkanlık Defteri'ni Linux'tan kaldirir.
pkill -f "aliskanlik-defteri/aliskanlik-defteri.py" 2>/dev/null || true
rm -rf "$HOME/.local/share/aliskanlik-defteri" "$HOME/.config/aliskanlik-defteri" "$HOME/.cache/aliskanlik-defteri" \
       "$HOME/.local/share/applications/aliskanlik-defteri.desktop" "$HOME/.config/autostart/aliskanlik-defteri.desktop"
echo "Kaldirildi."
