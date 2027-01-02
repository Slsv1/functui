from collections.abc import Generator, Iterable, Callable, Hashable
from abc import ABC, abstractmethod
from enum import Flag, auto
from dataclasses import dataclass
from typing import Any
from ._color import *
from ._geometry import Box, Rect
from functools import lru_cache
import wcwidth

def clamp(n, smallest, largest): return max(smallest, min(n, largest))

def even_divide(num, denomenator) -> list[int]:
    return [num // denomenator + (1 if x < num % denomenator else 0) for x in range(denomenator)]

def intersperse[T](iterable: Iterable[T], sep: T) -> Iterable[T]:
    """Yield elements with sep inserted between them.

    Example:
        >>> from functui.classes import intersperse
        >>> list(intersperse([1, 2, 3], 0))
        [1, 0, 2, 0, 3]
    """
    iterator = iter(iterable)
    try:
        first = next(iterator)
    except StopIteration:
        return
    yield first
    for item in iterator:
        yield sep
        yield item

def measure_char(chr: str, /):
    return wcwidth.wcwidth(chr)
def measure_text(txt: str, /):
    return wcwidth.wcswidth(txt)

@lru_cache(maxsize=2048)
def find_largest_substring(text: str | list[str], max_width: int) -> tuple[int, int]:
    width = 0

    for i, char in enumerate(text):
        char_width = measure_char(char)
        if width + char_width > max_width:
            return i, width
        width += char_width

    return len(text), width


# General Data Structures

type NodeID = Hashable

class StyleAttr(Flag):
    """Flags representing different syles.

    Attributes:
        BOLD
        BLINK
        REVERSE
        ITALIC: Sometimes not supported.
        UNDERLINE
        STRIKE_THROUGH: Sometimes not supported.
        DIM
    """
    BOLD = auto()
    BLINK = auto()
    REVERSE = auto()
    ITALIC = auto()
    UNDERLINE = auto()
    STRIKE_THROUGH = auto()
    DIM = auto()


class ComputedStyle(NamedTuple):
    """An immutable dataclass for style attributes that can be rendered.

    Attributes:
        fg: Foreground
        bg: Background
        char_style: Styling flags.
    """
    fg: TerminalColor = Color4.RESET
    bg: TerminalColor = Color4.RESET
    attrs: StyleAttr = StyleAttr(0)

class Char(NamedTuple):
    char: str
    width: int = 1


def str_to_chars(content: str) -> tuple[Char, ...]:
    return tuple(Char(i, measure_char(i)) for i in content)

class Segment(NamedTuple):
    chars: str
    style: ComputedStyle
    length: int

class Ctx(NamedTuple):
    style: ComputedStyle
    bg_char: str
    box: Box
    """Background character.
    Assumed a width of one."""

    @property
    def width(self):
        return self.box.width

    @property
    def height(self):
        return self.box.height

    @staticmethod
    def gen_surround(head: Segment, mid: Iterable[Segment], tail: Segment) -> Iterable[Segment]:
        yield head
        yield from mid
        yield tail

    def clamp_vertical(self, lines: Iterable[Iterable[Segment]], max_height: int) -> Iterable[Iterable[Segment]]:
        total = 0
        for line in lines:
            total += 1
            yield line
            if total >= max_height:
                return

    def pad_bottom(self, extra_height: int, width: int) -> Iterable[Iterable[Segment]]:
        empty = Segment(self.bg_char * width, self.style, width)
        for _ in range(extra_height):
            yield empty,


    def fit_horizontal(self, seg: Segment, max_width: int) -> Iterable[Segment]:
        if seg.length > max_width:
            # cut
            idx, length = find_largest_substring(seg.chars, max_width)
            yield Segment(seg.chars[:idx], self.style, length)
            # if text contained a wide char and we could not fit evently into the mex_width, then insert a space
            if length < max_width:
                yield Segment(self.bg_char, self.style, 1)
            return


        # add padding if text was not enough
        padd_width = max_width - seg.length
        yield seg
        yield Segment(self.bg_char * padd_width, self.style, padd_width)

    def gen_hclip(self, line: Iterable[Segment], max_width: int):
        total = 0
        for segment in line:
            if total + segment.length > max_width:
                if total != max_width:
                    yield Segment(self.bg_char, self.style, 1)
@dataclass
class Result:
    build: Iterable[Iterable[Segment]]
    # def as_ansi(self):
    #     return "\n".join("".join(s.char for s in line) for line in self.build)

@dataclass(frozen=True)
class Layout:
    gen: Callable[[], Generator]
    desired_size: Rect
    def __or__[T](self, other: Callable[[Self], T]) -> T:
        return other(self)
    def render(self, width: int, height: int):
        gen = self.gen()
        box = Box(width, height)
        ctx = Ctx(ComputedStyle(), " ", box)




# class Layout(ABC):
#     def __or__[T](self, other: Callable[[Self], T]) -> T:
#         return other(self)
#     def render(self, width: int, height: int):
#         ctx = Ctx(ComputedStyle(), " ")
#         box = Box(width, height)
#         iterable = self.layout(box)
#
#         return Result(iterable(ctx))
#     @abstractmethod
#     def layout(self, box: Box) -> Iterable[Iterable[Segment]]:
#         raise NotImplemented
#     @abstractmethod
#     def generate(self, size: Rect, ctx: Ctx):
#         raise NotImplemented
#     @abstractmethod
#     def min_size(self, size: Rect) -> Rect:
#         raise NotImplemented

