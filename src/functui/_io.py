from ._classes import StyleAttr, Segment, Layout
from collections.abc import Iterable
from ._color import *
from functools import cache

ANSI_RESET_STYLES = "\033[0m"

@cache
def _default_color_to_fg_ansi(color: TerminalColor):
    if isinstance(color, int):
        if color == -1:
            return f"\033[39m"
        return f"\033[38;5;{color}m"
    else:
        return f"\033[38;2;{color.r};{color.g};{color.b}m"
@cache
def _default_color_to_bg_ansi(color: TerminalColor):
    if isinstance(color, int):
        if color == -1:
            return f"\033[49m"
        return f"\033[48;5;{color}m"
    else:
        return f"\033[48;2;{color.r};{color.g};{color.b}m"

@cache
def _style_to_ansi(style: StyleAttr):
    out = []
    if StyleAttr.BOLD in style:
        out.append("\033[1m")
    if StyleAttr.ITALIC in style:
        out.append("\033[3m")
    if StyleAttr.UNDERLINE in style:
        out.append("\033[4m")
    if StyleAttr.BLINK in style:
        out.append("\033[5m")
    if StyleAttr.REVERSE in style:
        out.append("\033[7m")
    if StyleAttr.STRIKE_THROUGH in style:
        out.append("\033[9m")
    if StyleAttr.DIM in style:
        out.append("\033[2m")
    return "".join(out)

def _render_ansi_line(line: Iterable[Segment]) -> str:
    out = []

    curr_attrs = StyleAttr(0)
    curr_fg = Color4.RESET
    curr_bg = Color4.RESET
    
    # Pre-compute the reset color ANSI strings to avoid function call overhead
    reset_fg_ansi = _default_color_to_fg_ansi(Color4.RESET)
    reset_bg_ansi = _default_color_to_bg_ansi(Color4.RESET)

    for (pixel_char, pixel_style, _) in line:
        pixel_attrs = pixel_style.attrs

        # 1. Handle Style Changes
        if curr_attrs != pixel_attrs:
            attr_changes = curr_attrs ^ pixel_attrs
            new_attrs = attr_changes & pixel_attrs
            removed_style = bool(attr_changes & curr_attrs)
            curr_attrs = pixel_attrs

            if removed_style:
                out.append(ANSI_RESET_STYLES)
                out.append(_style_to_ansi(pixel_attrs))
                out.append(_default_color_to_fg_ansi(curr_fg))
                out.append(_default_color_to_bg_ansi(curr_bg))
            else:
                out.append(_style_to_ansi(new_attrs))

        # 2. Handle Foreground Color Changes
        p_fg = pixel_style.fg
        if curr_fg != p_fg:
            curr_fg = p_fg
            out.append(_default_color_to_fg_ansi(curr_fg))

        # 3. Handle Background Color Changes
        p_bg = pixel_style.bg
        if curr_bg != p_bg:
            curr_bg = p_bg
            out.append(_default_color_to_bg_ansi(curr_bg))

        # 4. Append the character
        out.append(pixel_char)

    out.append(ANSI_RESET_STYLES)
    out.append(reset_fg_ansi)
    out.append(reset_bg_ansi)

    return "".join(out)

def render_simple(layout: Layout, width: int, height: int):
    res = layout.render(width, height)
    # return res.as_ansi()
    return "\n".join(_render_ansi_line(line) for line in res.build)
