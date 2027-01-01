"""Windows 95 title bar for kitty: navy strip, bold title and the three grey buttons (decorative). With several tabs, one next to the other."""
from kitty.fast_data_types import Screen, wcswidth
from kitty.tab_bar import DrawData, ExtraData, TabBarData, as_rgb
NAVY, GREY, SHADOW, BLACK, WHITE = (as_rgb(c) for c in (0x000080, 0xc0c0c0, 0x808080, 0x000000, 0xffffff))

def cut(t: str, n: int) -> str:
    if wcswidth(t) <= n: return t
    while t and wcswidth(t) > n - 1: t = t[:-1]
    return t + '…'

def draw_tab(dd: DrawData, screen: Screen, tab: TabBarData, before: int, max_len: int, index: int, is_last: bool, ed: ExtraData) -> int:
    single = index == 1 and is_last
    width = screen.columns - before if single else max_len
    title = tab.title.replace('\n', ' ')
    if title == '~' or title.startswith('~/'): title = 'A:\\WINDOWS' + title[1:].replace('/', '\\')   # Shinonome draws ~ as an overline
    def put(t: str, fg: int, bg: int) -> None: screen.cursor.fg, screen.cursor.bg = fg, bg; screen.draw(t)
    screen.cursor.italic = False; screen.cursor.bold = tab.is_active
    if width < 16:
        put(cut(title, max(1, width)), WHITE, NAVY if tab.is_active else SHADOW); return screen.cursor.x
    if single:
        t = cut('MS-DOS プロンプト - ' + title, width - 16)
        put(' ', WHITE, NAVY); put('C:', WHITE, BLACK); put(' ' + t + ' ' * (width - 15 - wcswidth(t)), WHITE, NAVY)
        put(' _ ', BLACK, GREY); put(' □ ', BLACK, GREY); put(' ', WHITE, NAVY); put(' × ', BLACK, GREY); put(' ', WHITE, NAVY)
    else:
        put(' ' + cut(title, width - 3) + ' ', WHITE if tab.is_active else GREY, NAVY if tab.is_active else SHADOW); put(' ', BLACK, GREY)
    screen.cursor.bold = False
    return screen.cursor.x
