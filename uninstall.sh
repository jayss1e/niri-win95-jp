#!/usr/bin/env bash
# Removes the theme and restores the files that install.sh moved aside.
set -euo pipefail
CONF=${XDG_CONFIG_HOME:-$HOME/.config}; DATA=${XDG_DATA_HOME:-$HOME/.local/share}
DIR=$DATA/win95-jp; BACKUP=$DATA/win95-jp-backup
for f in waybar/config.jsonc waybar/style.css fuzzel/fuzzel.ini mako/config swaylock/config fastfetch/config.jsonc kitty/tab_bar.py; do
    [ -L "$CONF/$f" ] && case "$(readlink "$CONF/$f")" in "$DIR"/*) rm "$CONF/$f" ;; esac
done
for f in kitty/kitty.conf niri/config.kdl; do
    [ -f "$CONF/$f" ] && sed -i --follow-symlinks '/win95-jp >>>/,/<<< win95-jp/d' "$CONF/$f"
done
if [ -d "$BACKUP" ]; then
    while IFS= read -r -d '' f; do
        to=$CONF/${f#"$BACKUP"/}
        if [ -e "$to" ] || [ -L "$to" ]; then echo "Kept in the backup, a newer one exists: $to"; else mkdir -p "$(dirname "$to")"; mv "$f" "$to"; echo "restored: $to"; fi
    done < <(find "$BACKUP" \( -type f -o -type l \) -print0)
    find "$BACKUP" -type d -empty -delete
fi
[ -L "$HOME/.local/bin/win95-jp" ] && rm "$HOME/.local/bin/win95-jp"
rm -rf "${DIR:?}" "$DATA/fonts/win95-jp" "${XDG_STATE_HOME:-$HOME/.local/state}/win95-jp"
echo "Done. Log out and back in to finish."
