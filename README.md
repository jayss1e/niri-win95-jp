# niri-win95-jp

A Japanese Windows 95 desktop for [niri](https://github.com/YaLTeR/niri), as it looked on a NEC PC-98. [En español](README.es.md).

![Desktop](screenshots/desktop.png)

| Start menu | Shut down menu |
|---|---|
| ![Start menu](screenshots/start-menu.png) | ![Shut down menu](screenshots/shutdown.png) |

- Waybar taskbar with real bevels, スタート button, window list and Japanese date
- fuzzel as the Start menu, mako notifications and swaylock colours
- kitty as an MS-DOS window, with its own title bar and an `A:¥WINDOWS>` prompt. The disk is A: because that was the boot drive on a PC-98, and the backslash looks like a yen sign, as in Japanese fonts of the time
- A spinning pixel art flag in fastfetch
- Nine wallpapers, in 1920x1080 and 2560x1080, and the script that draws them at any size

![Wallpapers](screenshots/wallpapers.png)

## Requirements

niri 25.11 or newer, waybar, fuzzel, mako, kitty, swaybg, swaylock, fastfetch, starship and python3. The Shinonome font is included.

Recommended: the [Chicago95](https://github.com/grassmunk/Chicago95) icons and a Nerd Fonts symbols font, which draws the icons on the bar. On Arch:

```sh
sudo pacman -S niri waybar fuzzel mako kitty swaybg swaylock fastfetch starship python ttf-nerd-fonts-symbols
yay -S chicago95-icon-theme-git chicago95-gtk-theme-git
```

## Install

```sh
./install.sh
```

Then log out and back in. niri has to start waybar and mako, either from your `config.kdl` or as services.

The theme lives in `~/.local/share/win95-jp`. Your waybar, fuzzel, mako, swaylock and fastfetch files are moved to `~/.local/share/win95-jp-backup` and replaced with links. Your niri and kitty files only get one `include` at the end. Your keybindings do not change.

To go back to what you had:

```sh
./uninstall.sh
```

For the DOS prompt, start starship from your shell as usual, for example `eval "$(starship init zsh)"`. Add `fastfetch` to your shell's startup file to see the flag in every terminal.

## Wallpapers

```sh
win95-jp wallpapers      # list them
win95-jp wallpaper       # next one, same as right click on スタート
win95-jp wallpaper tokyo
```

For another resolution, run this before installing. It needs numpy, pillow and `rsvg-convert`:

```sh
python3 wallpapers/src/generate.py 3440x1440
```

## Firefox

Optional and not installed by the script. Copy `extras/firefox/userChrome.css` to the `chrome` folder of your Firefox profile and set `toolkit.legacyUserProfileCustomizations.stylesheets` to `true` in `about:config`.

## Known limits

- The buttons on the kitty title bar are only decoration.
- Shinonome draws `~` as an overline and `\` as a yen sign everywhere in the terminal.

## License

GPL-3.0. See [CREDITS.md](CREDITS.md) for the parts made by others. This is a fan project, not affiliated with or endorsed by Microsoft or NEC.
