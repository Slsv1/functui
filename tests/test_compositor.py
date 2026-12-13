from functui import Compositor, Rect
from functui.nodes import text

def _to_string(lines):
    for l in lines:
        return "".join(px[1] for px in l)

def test_compositor():
    def view():
        return text("hej")

    c = Compositor({"main": lambda: view()})

    assert "main" in c._buffers
    assert len(c._buffers) == 1

    c._update_scratch_pad("main", [], Rect(3, 1))

    lines = c._scratch_pad.compose()
    string = _to_string(lines)

    assert string == "hej"
