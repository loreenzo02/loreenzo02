"""Genera las animaciones del perfil (chat-es.svg y chat-en.svg). Uso: python gen.py fuente.ttf carpeta"""
import sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

SRC, OUT = sys.argv[1], sys.argv[2]
def face(wdth, wght):
    f = instantiateVariableFont(TTFont(SRC), {"wdth": wdth, "wght": wght})
    return f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
BOLD, SEMI, MED = face(78, 700), face(100, 600), face(100, 500)

def text(s, x, y, size, font=MED, fill="#111"):
    """Texto como trazado: se ve igual sin tener la fuente instalada."""
    glyphs, cmap, upm = font
    k, pen, w = size / upm, SVGPathPen(font[0], ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip(".")), 0
    for ch in s:
        g = glyphs[cmap[ord(ch)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x + w, y)))
        w += g.width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>', w

SCENE = 6.0
def build(lang, role, hint, scenes):
    total, n = SCENE * len(scenes), len(scenes)
    pct = lambda sec: f"{sec / total * 100:.2f}%"
    css, body = [], []
    def show(name, a, b, extra=""):
        # visible entre a y b segundos, con entrada suave
        css.append(f"@keyframes {name}{{0%,{pct(a)}{{opacity:0;transform:translateY(14px)}}{pct(a+.3)},{pct(b)}{{opacity:1;transform:none}}{pct(b+.25)},100%{{opacity:0;transform:none}}}}.{name}{{opacity:0;animation:{name} {total}s infinite{extra}}}")
    for i, (q, lines) in enumerate(scenes):
        t0 = i * SCENE
        typed, w = text(q, 294, 330, 21, MED)
        css.append(f"@keyframes w{i}{{0%,{pct(t0+.2)}{{transform:scaleX(0);animation-timing-function:steps({len(q)})}}{pct(t0+1.4)},{pct(t0+1.55)}{{transform:scaleX(1)}}{pct(t0+1.56)},100%{{transform:scaleX(0)}}}}.w{i}{{transform:scaleX(0);transform-origin:294px 0;animation:w{i} {total}s infinite}}")
        body.append(f'<clipPath id="c{i}"><rect class="w{i}" x="294" y="300" width="{w+4:.0f}" height="44"/></clipPath><g clip-path="url(#c{i})">{typed}</g>')
        qs, w = text(q, 0, 0, 27, SEMI, "#fff")
        bw = w + 44
        show(f"q{i}", t0 + 1.6, t0 + 5.6)
        body.append(f'<g class="q{i}"><path fill="#111" d="M{776-bw+24:.0f} 36H752a24 24 0 0 1 24 24V86a4 4 0 0 1-4 4H{776-bw+24:.0f}a24 24 0 0 1-24-24V60a24 24 0 0 1 24-24z"/><g transform="translate({776-bw+22:.0f} 72)">{qs}</g></g>')
        show(f"d{i}", t0 + 1.95, t0 + 2.55)
        body.append(f'<g class="d{i}">' + "".join(f'<circle class="b" style="animation-delay:{k*.15}s" cx="{284+k*20}" cy="150" r="6.5" fill="#ff5a2b"/>' for k in range(3)) + "</g>")
        show(f"a{i}", t0 + 2.8, t0 + 5.6)
        body.append(f'<g class="a{i}{" still" if i == 0 else ""}">' + "".join(text(l, 276, 158 + k * 46, 41, BOLD)[0] for k, l in enumerate(lines)) + "</g>")
    show_static = ".still,.q0{opacity:1!important}"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 368" role="img" aria-label="{lang}">
<style>{"".join(css)}.b{{animation:hop .45s infinite alternate}}@keyframes hop{{to{{transform:translateY(-7px)}}}}.caret{{animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}{show_static}}}</style>
<clipPath id="card"><rect width="800" height="368" rx="22"/></clipPath>
<g clip-path="url(#card)"><rect width="800" height="368" fill="#fff"/><rect width="244" height="368" fill="#ff5a2b"/>
<path fill="#111" d="M46 28h42a18 18 0 0 1 18 18v26a18 18 0 0 1-18 18H46a18 18 0 0 1-18-18V46a18 18 0 0 1 18-18z"/><circle class="b" cx="49" cy="61" r="5.5" fill="#fff"/><circle class="b" style="animation-delay:.15s" cx="67" cy="61" r="5.5" fill="#fff"/><circle class="b" style="animation-delay:.3s" cx="85" cy="61" r="5.5" fill="#fff"/>
{text("Alejandro", 26, 252, 52, BOLD)[0]}{text("Lorenzo", 26, 300, 52, BOLD)[0]}{text(role, 28, 334, 18, MED)[0]}
<rect x="273" y="297" width="504" height="50" rx="25" fill="none" stroke="#111" stroke-width="2"/>
<circle cx="752" cy="322" r="17" fill="#111"/><path d="M752 330v-15m-6 6 6-6 6 6" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
{"".join(body)}</g><rect x=".5" y=".5" width="799" height="367" rx="22" fill="none" stroke="#d6d6d6"/></svg>'''
    open(f"{OUT}/chat-{hint}.svg", "w", encoding="utf-8", newline="\n").write(svg)
    return len(svg)

print(build("Alejandro Lorenzo, desarrollador full stack e IA. Conversación animada con preguntas y respuestas.", "Full stack e IA, Madrid", "es", [
    ("¿A qué te dedicas?", ["Hago software para", "seguros y sanidad"]),
    ("¿Y qué haces con IA?", ["Sistemas RAG, agentes", "y bots de WhatsApp"]),
    ("¿Dónde lo pruebo?", ["En mi portfolio:", "loreenzo02.github.io"]),
]), build("Alejandro Lorenzo, full stack and AI developer. Animated conversation with questions and answers.", "Full stack and AI, Madrid", "en", [
    ("What do you do?", ["I build software for", "insurance and healthcare"]),
    ("And with AI?", ["RAG systems, agents", "and WhatsApp bots"]),
    ("Can I try it?", ["Yes, on my portfolio:", "loreenzo02.github.io"]),
]))
