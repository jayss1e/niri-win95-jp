# niri-win95-jp

Un escritorio de Windows 95 japonés para [niri](https://github.com/YaLTeR/niri), como se veía en una NEC PC-98. [In English](README.md).

![Escritorio](screenshots/desktop.png)

## Requisitos

niri 25.11 o más nuevo, waybar, fuzzel, mako, kitty, swaybg, swaylock, fastfetch, starship y python3. La letra Shinonome ya viene incluida. Se recomiendan los íconos de [Chicago95](https://github.com/grassmunk/Chicago95) y una letra de símbolos de Nerd Fonts, que dibuja los íconos de la barra.

## Instalar y quitar

```sh
./install.sh
./uninstall.sh
```

Después de instalar, cierra sesión y vuelve a entrar. niri tiene que abrir waybar y mako, desde tu `config.kdl` o como servicios.

Tus archivos de waybar, fuzzel, mako, swaylock y fastfetch se guardan en `~/.local/share/win95-jp-backup`, y `uninstall.sh` los regresa a su lugar. A los de niri y kitty solo se les agrega un `include` al final. Tus atajos no cambian.

## Fondos

```sh
win95-jp wallpapers        # ver la lista
win95-jp wallpaper         # el siguiente, igual que clic derecho en スタート
win95-jp wallpaper tokyo
```

Para otra resolución, corre esto antes de instalar. Necesita numpy, pillow y `rsvg-convert`:

```sh
python3 wallpapers/src/generate.py 3440x1440
```

## Licencia

GPL-3.0. Lo hecho por otras personas está en [CREDITS.md](CREDITS.md). Es un proyecto de fans, sin relación con Microsoft ni NEC.
