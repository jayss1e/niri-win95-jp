#!/usr/bin/env bash
# Installs the theme for the current user. Everything it replaces is backed up, and uninstall.sh puts it back.
set -euo pipefail
SRC=$(cd "$(dirname "$0")" && pwd)
CONF=${XDG_CONFIG_HOME:-$HOME/.config}; DATA=${XDG_DATA_HOME:-$HOME/.local/share}
DIR=$DATA/win95-jp; BACKUP=$DATA/win95-jp-backup
[ "$(id -u)" -ne 0 ] || { echo "Run this as your user, not as root."; exit 1; }
missing=(); for c in niri waybar fuzzel mako kitty swaybg swaylock fastfetch starship python3; do command -v "$c" >/dev/null || missing+=("$c"); done
[ ${#missing[@]} -eq 0 ] || { echo "Missing programs: ${missing[*]}"; exit 1; }
NIRI=$CONF/niri/config.kdl; [ -f "$NIRI" ] || { echo "Could not find $NIRI"; exit 1; }
# Check everything that can fail before touching any file
niri validate -c "$NIRI" >/dev/null 2>&1 || { echo "Your niri config already has errors, fix them first: niri validate"; exit 1; }
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
echo 'overview { backdrop-color "#008080"; }' > "$tmp/a.kdl"; echo 'include "a.kdl"' > "$tmp/b.kdl"
niri validate -c "$tmp/b.kdl" >/dev/null 2>&1 || { echo "Your niri does not support include. You need 25.11 or newer."; exit 1; }
case "$DIR" in *[[:space:]\|\&\"]*) echo "Paths with spaces or quotes are not supported: $DIR"; exit 1 ;; esac

mkdir -p "$DIR" "$BACKUP" "$DATA/fonts/win95-jp"
cp -r "$SRC/theme/." "$DIR/"; mkdir -p "$DIR/bin" "$DIR/wallpapers"; cp "$SRC/bin/win95-jp" "$DIR/bin/"; cp "$SRC"/wallpapers/*.png "$DIR/wallpapers/"
cp "$SRC"/fonts/*.ttf "$DATA/fonts/win95-jp/"; fc-cache -f "$DATA/fonts/win95-jp" || true
grep -rlI --exclude=windows.kitty '@DIR@' "$DIR" | while IFS= read -r f; do sed -i "s|@DIR@|$DIR|g" "$f"; done
chmod +x "$DIR/bin/win95-jp" "$DIR/waybar/clock.sh"

ours() { [ -L "$1" ] && case "$(readlink "$1")" in "$DIR"/*) return 0 ;; esac; return 1; }
aside() {   # move the user's own file to the backup, once
    ours "$1" && { rm "$1"; return; }
    { [ -e "$1" ] || [ -L "$1" ]; } || return 0
    local to=$BACKUP/${1#"$CONF"/}; [ ! -e "$to" ] || { echo "Already in the backup, move it yourself: $1"; exit 1; }
    mkdir -p "$(dirname "$to")"; mv "$1" "$to"; echo "backup: $1"
}
link() { mkdir -p "$(dirname "$2")"; aside "$2"; ln -s "$DIR/$1" "$2"; }
block() {   # add an include between markers
    grep -qF 'win95-jp >>>' "$1" 2>/dev/null && return 0
    mkdir -p "$(dirname "$1")"; [ ! -s "$1" ] || [ -z "$(tail -c1 "$1")" ] || echo >> "$1"
    printf '%s win95-jp >>>\n%s\n%s <<< win95-jp\n' "$2" "$3" "$2" >> "$1"
}
aside "$CONF/waybar/config"
link waybar/config.jsonc "$CONF/waybar/config.jsonc"; link waybar/style.css "$CONF/waybar/style.css"
link fuzzel.ini "$CONF/fuzzel/fuzzel.ini"; link mako "$CONF/mako/config"; link swaylock "$CONF/swaylock/config"
link fastfetch/config.jsonc "$CONF/fastfetch/config.jsonc"
block "$CONF/kitty/kitty.conf" '#' "include $DIR/kitty/kitty.conf"
link kitty/tab_bar.py "$CONF/kitty/tab_bar.py"
block "$NIRI" '//' "include \"$DIR/niri.kdl\""
if ! niri validate -c "$NIRI" >/dev/null 2>&1; then
    sed -i --follow-symlinks '/win95-jp >>>/,/<<< win95-jp/d' "$NIRI"
    echo "niri rejected the theme, so the include was removed. Run ./uninstall.sh to undo the rest."; exit 1
fi
mkdir -p "$HOME/.local/bin"; ln -sfn "$DIR/bin/win95-jp" "$HOME/.local/bin/win95-jp"
echo; echo "Done. Log out and back in, or restart waybar and mako and run: win95-jp start"
echo "Your previous files are in $BACKUP"
