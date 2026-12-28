from functools import reduce, partial, lru_cache, cache
from enum import Enum, auto
import itertools
from typing import NamedTuple, Iterable, Self, Callable, Iterator, Sequence
from dataclasses import dataclass
from itertools import chain


from ._classes import Ctx, Layout, even_divide, measure_char, find_largest_substring, Segment
from ._geometry import Box, Rect, Coordinate


# This is a mess, but if it works, dont break it it.
# Not as much anymore though!

class Allignment(Enum):
    """Text Justification.

    Used by :func:`functui.nodes.adaptive_text`

    Attributes:
        LEFT:
        CENTER:
        RIGHT:
        JUSTIFIED:
    """
    LEFT = auto()
    CENTER = auto()
    RIGHT = auto()
    JUSTIFIED = auto()


# TODO: maybe someday
# @dataclass(frozen=True)
# class TokenWrapRules:
#     illigal_start_chars: tuple[str, ...]
#     illigal_end_chars: tuple[str, ...]




type Token = tuple[str, int, int, bool]
"""content, start_at, width, is_space"""

def split_by_tokens(line: str, white_space_chars: tuple[str, ...]) -> Iterable[Token]:
    """Crate a generator that splits a string without newline chars into tokens.

    A token might be a word or a space.

    Args:
        line: A string without new line characters.
        white_space_chars: What characters should count as white space.
    """

    if len(line) == 0: return

    token_is_whitespace = line[0] in white_space_chars
    token = []
    token_width = 0
    token_start_at =0

    for index, char in enumerate(line):
        char_width = measure_char(char)

        # next token
        if token_is_whitespace != (char in white_space_chars):
            yield ("".join(token), token_start_at, token_width, token_is_whitespace)

            # set new token data
            token_width = 0
            token.clear()
            token_is_whitespace = not token_is_whitespace
            token_start_at = index

        # add char to token
        token.append(char)
        token_width += char_width

    if token:
        yield("".join(token), token_start_at, token_width, token_is_whitespace)

def wrap_tokens_if_possible(tokens: Iterable[Token], max_width: int) -> Iterable[Token]:
    """If any token's width exceeds the max width, then split that token."""
    token_gen = iter(tokens)

    # TODO TODO TODO: this is hacky
    if max_width <= 1:
        yield from token_gen
        return

    next_token = next(token_gen)

    while True:
        token_data, token_start_at, token_width, token_is_whitespace = next_token

        # single token too long for line, then wrap
        if token_width > max_width: 
            end, width = find_largest_substring(token_data, max_width)

            token_start = token_data[:end]

            yield (token_start, token_start_at, width, token_is_whitespace)

            token_end = token_data[end:]
            next_token = (token_end, token_start_at + len(token_start), token_width-width, token_is_whitespace)

        else:
            yield next_token

            try:
                next_token = next(token_gen)
            except StopIteration:
                return




# int is start at index
def wrap_line_keep_space(
    content: str,
    max_width: int,
    white_space_chars: tuple[str, ...] = (" ",),
) -> Iterator[tuple[Token, ...]]:
    """Wrap a line that does not contain new line characters and keep ends."""
    if max_width == 0: return

    # when line that contains a "\n\n" is split, we need to keep the '' between the new line chars
    if len(content) == 0:
        yield (('', 0, 0, True),)
        return
    line = []
    line_width = 0
    for token in wrap_tokens_if_possible(split_by_tokens(content, white_space_chars), max_width):
        _, _, token_width, _ = token
        # wrap line
        if token_width + line_width > max_width:
            yield tuple(line)
            line.clear()
            line_width = 0
        # add token to line
        line_width += token_width
        line.append(token)
    if line:
        yield tuple(line)

@lru_cache(2048)
def wrap_line_trim_ends(
    content: str,
    max_width: int,
    white_space_chars: tuple[str, ...] = (" ",),
):
    return tuple(_wrap_line_trim_ends(content, max_width, white_space_chars))

def _wrap_line_trim_ends(
    content: str,
    max_width: int,
    white_space_chars: tuple[str, ...] = (" ",),
) -> Iterable[tuple[Token, ...]]:
    """Wrap a line that does not contain new line characters and trim ends."""
    if max_width == 0: return

    # when line that contains a "\n\n" is split, we need to keep the '' between the new line chars
    if len(content) == 0:
        yield (('', 0, 0, True),)
        return

    line = []
    line_width = 0
    for token in wrap_tokens_if_possible(split_by_tokens(content, white_space_chars), max_width):
        _, _, token_width, token_is_whitespace = token
        # wrap line
        if token_width + line_width > max_width:
            # white space
            if line and line[-1][3]:
                line = line[:-1]

            yield tuple(line)
            line.clear()
            line_width = 0
            if token_is_whitespace:
                continue
        # add token to line
        line_width += token_width
        line.append(token)
    if line:
        yield tuple(line)

def token_sum(line: Iterable[Token]) -> int:
    """Get the total width of a token."""
    return sum(i[2] for i in line)

def merge_token_contents(line: Iterable[Token]) -> str:
    return "".join(i[0] for i in line)

def justify_tokens(line: Sequence[Token], to_fill: int) -> Iterator[Token]:
    rations = even_divide(to_fill, len(line) - 1)

    for i, token in enumerate(line[:-1]):
        yield token
        space_len = rations[i]
        yield (" "*space_len, token[1],space_len, True)
    yield line[-1]


def adaptive_text(
        string: str, / , *,
        allignment = Allignment.LEFT,
        trim_ends = True,
        white_space_chars: tuple[str, ...] = (" ",)
):
    """A data node for text that can be wrapped."""
    lines = tuple(string.splitlines())

    wrap_line = wrap_line_trim_ends if trim_ends else wrap_line_keep_space

    def _min_size(size: Rect):
        lines_of_tokens = list(itertools.chain.from_iterable(
            wrap_line(line, size.width, white_space_chars) for line in lines
        ))

        return Rect(
            max((token_sum(line) for line in lines_of_tokens), default=0),
            len(lines_of_tokens)
        )

    def _gen_adaptive_text(ctx: Ctx):
        wrap_line = wrap_line_trim_ends if trim_ends else wrap_line_keep_space
        dy = 0
        for line in lines:
            for wrapped_line in wrap_line(line, ctx.width, white_space_chars):
                line_width = token_sum(wrapped_line)

                if dy == ctx.height:
                    break

                if allignment == Allignment.RIGHT:
                    dx = ctx.width - line_width
                    # frame.draw_string_line(merge_token_contents(wrapped_line), box.position + Coordinate(dx, dy))

                elif allignment == Allignment.CENTER:
                    dx = (ctx.width - line_width) // 2
                    # frame.draw_string_line(merge_token_contents(wrapped_line), box.position + Coordinate(dx, dy))

                else: # left and justified
                    if allignment == Allignment.JUSTIFIED and len(wrapped_line) > 1: # allignment == Allignment.JUSTIFIED:
                        left_over = ctx.width - line_width
                        wrapped_line = justify_tokens(wrapped_line, left_over)
                    token_str = merge_token_contents(wrapped_line)
                    yield ctx.fit_horizontal(Segment(token_str, ctx.style, line_width), ctx.width)
                dy += 1

    return Layout(
        min_size=_min_size,
        gen=_gen_adaptive_text
    )
