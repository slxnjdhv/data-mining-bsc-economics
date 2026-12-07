"""SVG helpers for the animated teaching pictures (Week 2 plain-words blocks and key-point pictures)."""
# ---------------------------------------------------------------- svg helpers (same as Week 1)
def st(d=None, **v):
    parts = []
    if d is not None: parts.append(f"--d:{d}s")
    for k, val in v.items(): parts.append(f"--{k}:{val}px")
    return f' style="{";".join(parts)}"' if parts else ""

def T(x, y, txt, cls="et", d=None, anchor=None, **v):
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x}" y="{y}" class="{cls}"{a}{st(d, **v)}>{txt}</text>'

def R(x, y, w, h, cls, d=None, rx=4, **v):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="{cls}"{st(d, **v)}/>'

def C(cx, cy, r, cls, d=None, **v):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" class="{cls}"{st(d, **v)}/>'

def G(cls, inner, d=None, **v):
    return f'<g class="{cls}"{st(d, **v)}>{inner}</g>'

def PATH(dd, cls, d=None, marker=None):
    m = f' marker-end="url(#{marker})"' if marker else ""
    p = f'<path d="{dd}" class="{cls}"{m}{st(d)}/>'
    if marker and "a-draw" in cls:   # the arrowhead would show before the line is drawn: fade it in with the line
        p = f'<g class="a-fi"{st((d or 0) + 0.35)}>{p}</g>'
    return p

def ARROW(x1, y1, x2, y2, sid, d=None, cls="eln a-draw"):
    return PATH(f"M{x1},{y1} L{x2},{y2}", cls, d=d, marker=f"ah-{sid}")

def CYL(x, y, w, h, cls="ebox"):
    rx = w / 2
    return (f'<path d="M{x},{y} v{h} a{rx},10 0 0 0 {w},0 v-{h}" class="{cls}"/>'
            f'<ellipse cx="{x+rx}" cy="{y}" rx="{rx}" ry="10" class="{cls}"/>')

def svg(sid, vb, body):
    defs = (f'<defs><marker id="ah-{sid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" class="eah"/></marker></defs>')
    return f'<svg viewBox="{vb}" role="img" aria-hidden="true">{defs}{body}</svg>'

