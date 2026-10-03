from typing import NamedTuple, Protocol
from dataclasses import dataclass
from functools import partial
from enum import Flag, auto

from ._geometry import Coordinate, Box, Rect
from ._classes import ComputedStyle, Layout, Frame, StyleAttr, StyleRule, min_size_expand, min_size_constant, WrapperNode
from ._common import static_box, vshrink, padding

class WeightMap(NamedTuple):
    top: int
    bottom: int
    left: int
    right: int


def overlay_weight_maps(*maps: WeightMap) -> WeightMap:
    return WeightMap(*(max(dir) for dir in zip(*maps))) # pick highest weights along cardinal direction


class _GetIntersection(Protocol):
    def __call__(self, weight_map: WeightMap, /) -> str | None:
        ...

def _get_default_intersection(weight_map: WeightMap, /):
    return INTERSECTION_MAP.get(weight_map, None)


class BorderPart(Flag):
    LEFT = auto()
    RIGHT = auto()
    TOP = auto()
    BOTTOM = auto()

    TOP_LEFT = auto()
    TOP_RIGHT = auto()
    BOTTOM_RIGHT = auto()
    BOTTOM_LEFT = auto()

@dataclass(frozen=True, eq=True)
class BorderStyle:
    """Data structure that represents a border, may be used in :obj:`border_custom`."""
    left: str
    right: str
    top: str
    bottom: str
    top_left: str
    top_right: str
    bottom_right: str
    bottom_left: str

    reversed: BorderPart = BorderPart(0)


    # weight_map: WeightMap
    # get_intersection: GetIntersection

class BorderConnection(NamedTuple):
    position: Coordinate
    weight_map: WeightMap

INTERSECTION_MAP = {
    WeightMap(1, 1, 0, 1): "├",
    WeightMap(2, 1, 0, 1): "┝",
    WeightMap(1, 2, 0, 1): "┞",
    WeightMap(2, 2, 0, 1): "┟",
    WeightMap(1, 1, 0, 2): "┠",
    WeightMap(2, 1, 0, 2): "┡",
    WeightMap(1, 2, 0, 2): "┢",
    WeightMap(2, 2, 0, 2): "┣",
    WeightMap(3, 3, 0, 3): "╠",
    WeightMap(3, 3, 0, 1): "╟",
    WeightMap(1, 1, 0, 3): "╞",

    WeightMap(1, 1, 1, 0): "┤",
    WeightMap(2, 1, 1, 0): "┥",
    WeightMap(1, 2, 1, 0): "┦",
    WeightMap(2, 2, 1, 0): "┧",
    WeightMap(1, 1, 2, 0): "┨",
    WeightMap(2, 1, 2, 0): "┩",
    WeightMap(1, 2, 2, 0): "┪",
    WeightMap(2, 2, 2, 0): "┫",
    WeightMap(3, 3, 3, 0): "╣",
    WeightMap(3, 3, 1, 0): "╢",
    WeightMap(1, 1, 3, 0): "╡",

    WeightMap(0, 1, 1, 1): "┬",
    WeightMap(0, 1, 2, 1): "┭",
    WeightMap(0, 1, 1, 2): "┮",
    WeightMap(0, 1, 2, 2): "┯",
    WeightMap(0, 2, 1, 1): "┰",
    WeightMap(0, 2, 2, 1): "┱",
    WeightMap(0, 2, 1, 2): "┲",
    WeightMap(0, 2, 2, 2): "┳",
    WeightMap(0, 3, 3, 3): "╦",
    WeightMap(0, 1, 3, 3): "╤",
    WeightMap(0, 3, 1, 1): "╥",

    WeightMap(1, 0, 1, 1): "┴",
    WeightMap(1, 0, 2, 1): "┵",
    WeightMap(1, 0, 1, 2): "┶",
    WeightMap(1, 0, 2, 2): "┷",
    WeightMap(2, 0, 1, 1): "┸",
    WeightMap(2, 0, 2, 1): "┹",
    WeightMap(2, 0, 1, 2): "┺",
    WeightMap(2, 0, 2, 2): "┻",
    WeightMap(3, 0, 3, 3): "╩",
    WeightMap(3, 0, 1, 1): "╨",
    WeightMap(1, 0, 3, 3): "╧",

    WeightMap(1, 1, 1, 1): "┼",
    WeightMap(2, 1, 1, 1): "┽",
    WeightMap(1, 2, 1, 1): "┾",
    WeightMap(2, 2, 1, 1): "┿",
    WeightMap(1, 1, 2, 1): "╀",
    WeightMap(2, 1, 2, 1): "╁",
    WeightMap(1, 2, 2, 1): "╂",
    WeightMap(2, 2, 2, 1): "╃",
    WeightMap(1, 1, 1, 2): "╄",
    WeightMap(2, 1, 1, 2): "╅",
    WeightMap(1, 2, 1, 2): "╆",
    WeightMap(2, 2, 1, 2): "╇",
    WeightMap(1, 1, 2, 2): "╈",
    WeightMap(2, 1, 2, 2): "╉",
    WeightMap(1, 2, 2, 2): "╊",
    WeightMap(2, 2, 2, 2): "╋",
    WeightMap(3, 3, 3, 3): "╬",
    WeightMap(3, 3, 1, 1): "╫",
    WeightMap(1, 1, 3, 3): "╪",
}

BORDER_ROUNDED = BorderStyle(
    left="│",
    right="│",
    top="─",
    bottom="─",
    top_left="╭",
    top_right="╮",
    bottom_left="╰",
    bottom_right="╯",
)
BORDER_REGULAR = BorderStyle(
    left="│",
    right="│",
    top="─",
    bottom="─",
    top_left="┌",
    top_right="┐",
    bottom_left="└",
    bottom_right="┘",
)

BORDER_THICK = BorderStyle(
    left="┃",
    right="┃",
    top="━",
    bottom="━",
    top_left="┏",
    top_right="┓",
    bottom_left="┗",
    bottom_right="┛",
)

BORDER_DOUBLE = BorderStyle(
    left="║",
    right="║",
    top="═",
    bottom="═",
    top_left="╔",
    top_right="╗",
    bottom_left="╚",
    bottom_right="╝",
)
BORDER_ASCII = BorderStyle(
    left="|",
    right="|",
    top="-",
    bottom="-",
    top_left="+",
    top_right="+",
    bottom_left="+",
    bottom_right="+",
)
BORDER_DASHED = BorderStyle(
    left="╎",
    right="╎",
    top="╌",
    bottom="╌",
    top_left="┌",
    top_right="┐",
    bottom_left="└",
    bottom_right="┘",
)

BORDER_THICK_DASHED = BorderStyle(
    left="╏",
    right="╏",
    top="╍",
    bottom="╍",
    top_left="┏",
    top_right="┓",
    bottom_left="┗",
    bottom_right="┛",
)

BORDER_ROUNDED_DASHED = BorderStyle(
    left="╎",
    right="╎",
    top="╌",
    bottom="╌",
    top_left="╭",
    top_right="╮",
    bottom_left="╰",
    bottom_right="╯",
)
BORDER_TALL = BorderStyle(
    left="▊",
    right="▎",
    top="▔",
    bottom="▁",
    top_left="▊",
    top_right="▎",
    bottom_left="▊",
    bottom_right="▎",
    reversed=BorderPart.LEFT | BorderPart.TOP_LEFT | BorderPart.BOTTOM_LEFT, 
)

def vbar_custom(char: str = "|") -> Layout:
    """Vertical bar build with a custom character."""
    return Layout(
        func=vbar_custom,
        min_size=min_size_constant(Rect(1, 1)),
        render=partial(_vbar_render, char)
    )

def _vbar_render(char: str, frame: Frame, box: Box):
    frame.draw_line_v(fill=char, at=box.position, len=box.height)

def hbar_custom(char: str="-") -> Layout:
    """Horizonatal bar build with a custom character."""
    return Layout(
        func=hbar_custom,
        min_size=min_size_constant(Rect(1, 1)),
        render=partial(_hbar_render, char)
    )

def _hbar_render(char: str, frame: Frame, box: Box):
    frame.draw_line_h(fill=char, at=box.position, len=box.width)

vbar: Layout = vbar_custom(BORDER_REGULAR.right)
"""Vertical bar."""

vbar_thick = vbar_custom(BORDER_THICK.right)
"""A thick vertical bar."""

vbar_double = vbar_custom(BORDER_DOUBLE.right)
"""A double vertical bar."""

vbar_ascii = vbar_custom(BORDER_ASCII.right)
"""An ascii vertical bar."""

hbar = Layout(
    func=hbar_custom,
    min_size=min_size_constant(Rect(1, 1)),
    render = partial(_hbar_render, BORDER_REGULAR.top)

)
"""Horizontal bar."""

hbar_thick = hbar_custom(BORDER_THICK.top)
"""A thick horizontal bar."""

hbar_double = hbar_custom(BORDER_DOUBLE.top)
"""A double horizontal bar."""

hbar_ascii = hbar_custom(BORDER_REGULAR.top)
"""An ascii horizontal bar."""

def border_custom(style: BorderStyle) -> WrapperNode:
    """Puts a border around a layout in a custom style."""
    def _custom_border(child: Layout):
        return Layout(
            func=border_custom,
            min_size=min_size_expand(child.min_size, 2, 2),
            render=partial(_border_render, style, child),
        )
    return _custom_border


border = border_custom(style=BORDER_REGULAR)
"""Puts a border around a layout.

Examples:
    >>> from functui import render_simple
    >>> from functui.nodes import text, border
    >>> layout = text("border") | border
    >>> print(render_simple(layout, 32, 3))
    ┌──────────────────────────────┐
    │border                        │
    └──────────────────────────────┘
"""
border_rounded = border_custom(style=BORDER_ROUNDED)
"""Puts a rounded border around a layout.

Examples:
    >>> from functui import render_simple
    >>> from functui.nodes import text, border_rounded
    >>> layout = text("border_rounded") | border_rounded
    >>> print(render_simple(layout, 32, 3))
    ╭──────────────────────────────╮
    │border_rounded                │
    ╰──────────────────────────────╯
"""
border_thick = border_custom(style=BORDER_THICK)
"""Puts a thick border around a layout.

Examples:
    >>> from functui import render_simple
    >>> from functui.nodes import text, border_thick
    >>> layout = text("border_thick") | border_thick
    >>> print(render_simple(layout, 32, 3))
    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
    ┃border_thick                  ┃
    ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
"""
border_double = border_custom(style=BORDER_DOUBLE)
"""Puts a double-line border around a layout.

Examples:
    >>> from functui import render_simple
    >>> from functui.nodes import text, border_double
    >>> layout = text("border_double") | border_double
    >>> print(render_simple(layout, 32, 3))
    ╔══════════════════════════════╗
    ║border_double                 ║
    ╚══════════════════════════════╝
"""
border_ascii = border_custom(style=BORDER_ASCII)
"""Puts an ASCII border around a layout.

Examples:
    >>> from functui import render_simple
    >>> from functui.nodes import text, border_ascii
    >>> layout = text("border_ascii") | border_ascii
    >>> print(render_simple(layout, 32, 3))
    +------------------------------+
    |border_ascii                  |
    +------------------------------+
"""

border_dashed = border_custom(style=BORDER_DASHED)
"""Puts a dashed border around a layout.

Examples:
    >>> from functui import render_simple
    >>> from functui.nodes import text, border_dashed
    >>> layout = text("border_dashed") | border_dashed
    >>> print(render_simple(layout, 32, 3))
    ┌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌┐
    ╎border_dashed                 ╎
    └╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌┘
"""

border_rounded_dashed = border_custom(style=BORDER_ROUNDED_DASHED)
"""Puts a rounded dashed border around a layout.

Examples:
    >>> from functui import render_simple
    >>> from functui.nodes import text, border_rounded_dashed
    >>> layout = text("border_rounded_dashed") | border_rounded_dashed
    >>> print(render_simple(layout, 32, 3))
    ╭╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╮
    ╎border_rounded_dashed         ╎
    ╰╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╯
"""

border_thick_dashed = border_custom(style=BORDER_THICK_DASHED)
"""Puts a thick dashed border around a layout.

Examples:
    >>> from functui import render_simple
    >>> from functui.nodes import text, border_thick_dashed
    >>> layout = text("border_dashed") | border_thick_dashed
    >>> print(render_simple(layout, 32, 3))
    ┏╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍┓
    ╏border_dashed                 ╏
    ┗╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍┛
"""

border_tall = border_custom(style=BORDER_TALL)
"""Puts a thick dashed border around a layout.

Examples:
    >>> from functui import render_simple
    >>> from functui.nodes import text, border_thick_dashed
    >>> layout = text("border_dashed") | border_thick_dashed
    >>> print(render_simple(layout, 32, 3))
    ┏╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍┓
    ╏border_dashed                 ╏
    ┗╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍╍┛
"""

def _border_render(style: BorderStyle, child: Layout, frame: Frame, box: Box):
    if style.reversed:
        reversed_frame = frame.with_style(ComputedStyle(
            attrs = frame.default_style.attrs | StyleAttr.REVERSE,
            fg = frame.default_style.fg,
            bg = frame.default_style.bg,
        ))
        (reversed_frame if BorderPart.LEFT in style.reversed else frame).draw_line_v(fill=style.left, at=box.position, len=box.height)
        (reversed_frame if BorderPart.TOP in style.reversed else frame).draw_line_h(fill=style.top, at=box.position, len=box.width)
        (reversed_frame if BorderPart.RIGHT in style.reversed else frame).draw_line_v(fill=style.right, at=box.position + Coordinate(box.width-1, 0), len=box.height)
        (reversed_frame if BorderPart.BOTTOM in style.reversed else frame).draw_line_h(fill=style.bottom, at=box.position + Coordinate(0, box.height-1), len=box.width)

        (reversed_frame if BorderPart.TOP_LEFT in style.reversed else frame).draw_pixel(fill=style.top_left, at=box.position + Coordinate(0, 0))
        (reversed_frame if BorderPart.TOP_RIGHT in style.reversed else frame).draw_pixel(fill=style.top_right, at=box.position + Coordinate(box.width-1, 0))
        (reversed_frame if BorderPart.BOTTOM_RIGHT in style.reversed else frame).draw_pixel(fill=style.bottom_right, at=box.position + Coordinate(box.width-1, box.height-1))
        (reversed_frame if BorderPart.BOTTOM_LEFT in style.reversed else frame).draw_pixel(fill=style.bottom_left, at=box.position + Coordinate(0, box.height-1))

    else:
        frame.draw_line_v(fill=style.left, at=box.position, len=box.height)
        frame.draw_line_h(fill=style.top, at=box.position, len=box.width)
        frame.draw_line_v(fill=style.right, at=box.position + Coordinate(box.width-1, 0), len=box.height)
        frame.draw_line_h(fill=style.bottom, at=box.position + Coordinate(0, box.height-1), len=box.width)

        frame.draw_pixel(fill=style.top_left, at=box.position + Coordinate(0, 0))
        frame.draw_pixel(fill=style.top_right, at=box.position + Coordinate(box.width-1, 0))
        frame.draw_pixel(fill=style.bottom_right, at=box.position + Coordinate(box.width-1, box.height-1))
        frame.draw_pixel(fill=style.bottom_left, at=box.position + Coordinate(0, box.height-1))

    child.render(frame, box.resize(-1, -1, -1, -1))

def border_with_title(title: Layout, border_node=border):
    """Border with a title attached on top.

    Args:
        title: Layout to render on top.
        border_node: WrapperNode to put around child layout."""
    def _border_with_title(child: Layout):
        return static_box([
            border_node(child),
            vshrink(padding(0, 0, 1, 1)(title)),
        ])
    return _border_with_title
