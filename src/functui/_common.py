from typing import Iterable
from ._classes import Ctx, Layout, Segment, Rect, Char, measure_text

def text(content: str):
    text_height = 1
    text_len = measure_text(content)
    def _min_size(_: Rect):
        return Rect(text_len, 1)

    def _get_text(ctx: Ctx):
        yield ctx.fit_horizontal(Segment(content, ctx.style, text_len), ctx.size.width)

        not_filled = ctx.size.height - text_height

        # add extra horizontal backgroun
        if not_filled <= 0: return
        yield from ctx.pad_bottom(not_filled)


    return Layout(
        gen=_get_text,
        min_size=_min_size
    )

def border():
    def _border(child: Layout):
        def _min_size(size: Rect):
            return child.min_size(size.resize(-2, -2)).resize(2, 2)
        def _gen_border(ctx: Ctx):
            top = Segment("".join(("x","-" * (ctx.size.width - 2), "x")), ctx.style, ctx.size.width)
            bottom = Segment("".join(("x","-" * (ctx.size.width - 2), "x")), ctx.style, ctx.size.width)
            left = Segment("|", ctx.style, 1)
            right = Segment("|", ctx.style, 1)
            yield top,
            yield from (ctx.gen_surround(left, line, right) for line in
                child.gen(ctx.with_size(ctx.size.width-2, ctx.size.height-2))
            )
            yield bottom,

        return Layout(
            gen=_gen_border,
            min_size=_min_size,
        )
    return _border


def vbox(children: Iterable[Layout]):
    def _min_size(size: Rect):
        return size
    def _gen_vbox(ctx: Ctx):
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

    return Layout(
        gen=_gen_vbox,
        min_size=_min_size,
    )



