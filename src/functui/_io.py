"""Functions to convert layouts to styled strings that can be rendered in a terminal."""
from ._color import Color, Color4, TerminalColor
from ._classes import StyleAttr, Strip, ComputedStyle, CharBuffer, Layout, Frame, ResultData
from ._geometry import Rect
from typing import TYPE_CHECKING, Callable, Hashable, Sequence
from dataclasses import dataclass, field

from ._xterm import TerminalIO

from functools import cache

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


ANSI_RESET_STYLES = "\033[0m"


# def _render_ansi_old(screen: Screen) -> str:
#     out = []
#     lines = screen.split_by_lines()
#
#     for line in lines:
#         line.append(Pixel("", style=ComputedStyle(fg=Color4.RESET, bg=Color4.RESET)))
#
#     curr_style = StyleAttr(0)
#     curr_fg = Color4.RESET
#     curr_bg = Color4.RESET
#     for line in lines:
#         for pixel in line:
#             line_str = []
#             if curr_style != pixel.style.attrs:
#                 style_changes = (curr_style ^ pixel.style.attrs)
#                 new_style =  style_changes & pixel.style.attrs
#                 removed_style = bool(style_changes & curr_style)
#                 curr_style = pixel.style.attrs
#                 # apparantly ANSI_RESET_STYLES also resets color, so we need to set it back.
#                 line_str = \
#                     [ANSI_RESET_STYLES, style_to_ansi(pixel.style.attrs), default_color_to_fg_ansi(curr_fg), default_color_to_bg_ansi(curr_bg)]\
#                     if removed_style\
#                     else [style_to_ansi(new_style)]
#             if curr_fg != pixel.style.fg and pixel.style.fg is not None:
#                 curr_fg = pixel.style.fg
#                 line_str.append(default_color_to_fg_ansi(curr_fg))
#             if curr_bg != pixel.style.bg and pixel.style.bg is not None:
#                 curr_bg = pixel.style.bg
#                 line_str.append(default_color_to_bg_ansi(curr_bg))
#             if len(line_str):
#                 out.extend(line_str)
#             out.append(pixel.char)
#         out.append("\n")
#     return "".join(out[:-1]) # -1 to remove the \n on the end

def _render_ansi(buffer: CharBuffer) -> str:
    out = []

    curr_attrs = StyleAttr(0)
    curr_fg = Color4.RESET
    curr_bg = Color4.RESET
    
    # Pre-compute the reset color ANSI strings to avoid function call overhead
    reset_fg_ansi = _default_color_to_fg_ansi(Color4.RESET)
    reset_bg_ansi = _default_color_to_bg_ansi(Color4.RESET)

    for line in buffer.compose():
        for (pixel_style, pixel_char) in line:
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

        # reset style at the end of each row
        if curr_attrs != StyleAttr(0) or curr_fg != Color4.RESET or curr_bg != Color4.RESET:
            curr_attrs = StyleAttr(0)
            curr_fg = Color4.RESET
            curr_bg = Color4.RESET
            out.append(ANSI_RESET_STYLES)
            out.append(reset_fg_ansi)
            out.append(reset_bg_ansi)
        out.append("\n")

    return "".join(out[:-1]) if out else ""


def render_simple(layout: Layout, width: int, height: int) -> str:
    """Convert a layout to a string with ansi escapecodes that can be displayed in a terminal.

    This is a shorthand for ``result_to_str(layout_to_result(...)))``.
    """

    buffer = CharBuffer()
    buffer.clear_and_resize(Rect(width, height))
    buffer.generate_bg()
    buffer.push_layout(layout)
    # print("strips: ----------------")
    # for s in screen.strips:
    #     for ss in s:
    #         print(ss.content)
    # print("end --------------------")
    return _render_ansi(buffer)


@dataclass
class Compositor:
    def __init__(self, functions: dict[Hashable, Callable[[], Layout]]) -> None:
        self._functions = functions
        self._dimensions = Rect(0, 0)
        self._buffers = {k: CharBuffer() for k in functions.keys()}
        self._last_tint: dict[Hashable, None | Color] = {k: None for k in functions.keys()}
        self._scratch_pad = CharBuffer()

    def _update_scratch_pad(
        self,
        focused_key: Hashable, 
        frozen: list[Hashable],
        frozen_tint: Color,
        target_dim: Rect
    ):
        scratch_pad = self._scratch_pad
        scratch_pad.clear_and_resize(target_dim)
        scratch_pad.generate_bg()

        # first push frozen
        for frozen_key in reversed(frozen):
            frozen_buffer = self._buffers[frozen_key]

            # regenerate if frozen dimensions are wrong
            if frozen_buffer.dimensions != target_dim or frozen_buffer.is_empty:
                frozen_buffer.clear_and_resize(target_dim)
                frozen_buffer.push_layout(self._functions[frozen_key]())

                scratch_pad.push_buffer_of_same_dimension(frozen_buffer)

            scratch_pad.push_buffer_of_same_dimension(frozen_buffer)
            if frozen_tint.a != 0.0:
                scratch_pad.apply_tint(frozen_tint)

        # then push and render main
        main_layout = self._functions[focused_key]()
        result = scratch_pad.push_layout(main_layout)
        return result



    def render(
        self,
        term: TerminalIO,
        focused_key: Hashable =  "main", /, *,
        frozen_tint: Color = Color(0, 0, 0, 0),
        frozen: list[Hashable] | None = None,
    ):
        """Render one or many layouts to terminal.

        Args:
            term:
                Terminal to render to.
            focused_key:
                The key for the main layout. Its view function is guaranteed to be called so that it can reflect the latest state.
            frozen_tint:
                Tint to apply to frozen layouts. WARNING: will apply the tint only
                to proper rgb colors (instances of :obj:`Color`) and not colors represented with integers (For example :obj:`Color4`)
            frozen:
                Keys for layouts to be rendered in the background.
                Layouts in front of the list will be rendered on top of those
                at the back of the list.
                Usually these layout's view function is not called to save on performance, however
                it will be called if it has been never called before or the old size of this layout is not the current target size.
        """
        term_dim = term.get_terminal_size()
        result = self._update_scratch_pad(focused_key, [] if frozen is None else frozen, frozen_tint, term_dim)

        # render to term
        ansi_str = _render_ansi(self._scratch_pad)
        term.print("\x1b[H" + ansi_str + "\033[39m\033[49m")
        return result
