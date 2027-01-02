from functools import partial
from typing import Iterable

from functui._geometry import Box
from ._classes import Ctx, Layout, Segment, Rect, Char, measure_text

def text(content: str):
    text_height = 1
    text_len = measure_text(content)
    def _text():
        available: Rect = yield
        ctx: Ctx = yield Rect(text_len, text_height)

        # render
        yield ctx.fit_horizontal(Segment(content, ctx.style, text_len), ctx.width)
        not_filled = ctx.height - 1
        # add extra horizontal backgroun
        if not_filled <= 0: return
        yield from ctx.pad_bottom(not_filled, ctx.width)

    return Layout(_text, Rect(text_len, text_height))


# def border():
#     def _border(child: Layout):
#         def _min_size(size: Rect):
#             return child.min_size(size.resize(-2, -2)).resize(2, 2)
#         def _layout(box: Box):
#             child_gen = child.layout(box.resize(-1, -1, -1, -1))
#             return partial(render_border, child_gen, box.rect)
#         return Layout(
#             layout=_layout,
#             min_size=_min_size,
#         )
#     return _border


def render_border(child, size, ctx: Ctx):
    top = Segment("".join(("x","-" * (size.width - 2), "x")), ctx.style, size.width)
    bottom = Segment("".join(("x","-" * (size.width - 2), "x")), ctx.style, size.width)
    left = Segment("|", ctx.style, 1)
    right = Segment("|", ctx.style, 1)
    yield top,
    yield from (ctx.gen_surround(left, line, right) for line in child(ctx))
    yield bottom,


def vbox(children: Iterable[Layout]):
    def _min_size(size: Rect):
        return size
    def _layout_vbox(box: Box):
        dy = 0
        for child in children:
            child_min_height = child.min_size(box.rect).height
            child_gen = child.layout(box.derive(0, dy, box.width, child_min_height))

        return (i for i in range lol)


    return Layout(
        layout=_gen_vbox,
        min_size=_min_size,
    )

class Vbox(Node):
    children: tuple[Node, ...]
    def min_size(self, size: Rect):
        ...
    def layout(self, box: Box) -> Generator:
        ...
    def generate(self, size: size, ctx: Ctx):
        ...
def vbox(children):
    ...


def render_vbox(children_and_size, size: Rect, ctx: Ctx):
    dy = 0
    for child in children:
        child_min_height = child.min_size(ctx.size).height
        child_gen = child.gen(ctx.with_size(ctx.size.width, child_min_height))
        if child_min_height + dy < ctx.size.height:
            # child fits within available space
            yield from child_gen
        else:
            if dy >= ctx.size.height:
                # child does not fit
                return
            # child clips partialy
            max_height = ctx.size.height - child_min_height - dy
            yield from ctx.clamp_vertical(child_gen, max_height)
            return
        dy += child_min_height
    # pad bottom
    if dy < ctx.size.height:
        yield from ctx.pad_bottom(ctx.size.height - dy)



