"""Gera assets/terminal.svg: terminal estilo neofetch com o Batman em ASCII.
Uso: python3 gen.py  (precisa de Pillow e internet p/ baixar os ícones)"""
import re, urllib.request
from html import escape
from PIL import Image, ImageEnhance, ImageOps

# --- Dracula ---
BG, BORDER, FG, COMMENT = "#282a36", "#44475a", "#f8f8f2", "#6272a4"
PURPLE, PINK, CYAN, GREEN = "#bd93f9", "#ff79c6", "#8be9fd", "#50fa7b"

USER, HOST = "vsilva", "linux"
INFO = [
    ("Role", "Fullstack Developer"),
    ("Focus", "Backend | DevOps | Cybersecurity"),
    ("Education", "Software Engineering @ FIAP"),
    ("Learning", "Architecture, CI/CD, Networking"),
    ("Editor", "whatever ships it"),
]
ABOUT = ["I like understanding the system as a whole,",
         "from interface to infrastructure."]
STACK = [("Python", "python"), ("Django", "django"), ("React", "react"),
         ("Tailwind", "tailwindcss"), ("Docker", "docker"), ("PostgreSQL", "postgresql"),
         ("Ansible", "ansible"), ("Linux", "linux"), ("Git", "git")]
CONTACTS = [("LinkedIn", "vinicius-castro-44a66924a"),
            ("GitHub", "ViniciusCastroo"),
            ("Email", "vsilvaoffice@gmail.com")]

W, H = 980, 680
COLS, CW, LH = 88, 4.8, 8          # colunas da arte, largura e altura do caractere
RAMP = ".:-=+*#%@@"                 # escuro -> claro


def ascii_art(path):
    im = Image.open(path).convert("RGB").crop((40, 0, 260, 200))   # foco no rosto
    im = ImageOps.autocontrast(im, cutoff=2)
    im = ImageEnhance.Color(im).enhance(1.6)
    im = ImageEnhance.Brightness(im).enhance(1.3)
    rows = round(COLS * im.height / im.width * CW / LH)
    im = im.resize((COLS, rows))
    pal = im.quantize(14)                       # poucas cores -> poucas classes CSS
    colors = pal.getpalette()[:14 * 3]
    gray = im.convert("L")
    lines = []
    for y in range(rows):
        spans, cur, buf = [], None, ""
        for x in range(COLS):
            ch = RAMP[gray.getpixel((x, y)) * (len(RAMP) - 1) // 255]
            c = pal.getpixel((x, y))
            if c != cur and buf:
                spans.append((cur, buf)); buf = ""
            cur, buf = c, buf + ch
        spans.append((cur, buf))
        lines.append(spans)
    css = "".join(f".c{i}{{fill:#{colors[3*i]:02x}{colors[3*i+1]:02x}{colors[3*i+2]:02x}}}"
                  for i in range(14))
    return lines, css


def icon(slug, color):
    url = f"https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/{slug}.svg"
    svg = urllib.request.urlopen(url, timeout=10).read().decode()
    return re.search(r'<path d="([^"]+)"', svg)[1]


def prompt(x, y, tail=""):
    return (f'<text x="{x}" y="{y}" class="t"><tspan class="u b">{USER}</tspan>'
            f'<tspan class="d">@</tspan><tspan class="h b">{HOST}</tspan>'
            f'<tspan class="d">:~$ </tspan>{tail}</text>')


def main():
    lines, art_css = ascii_art("assets/batman.png")
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{USER}@{HOST} terminal">',
           "<style>",
           "text{font-family:'JetBrains Mono','Fira Code',Consolas,Menlo,'DejaVu Sans Mono',monospace;white-space:pre}",
           f".t{{font-size:15px;fill:{FG}}}.a{{font-size:8px;font-weight:700}}",
           f".p{{font-size:13px;fill:{FG};font-family:ui-sans-serif,system-ui,'Segoe UI',sans-serif;font-weight:600}}",
           f".u{{fill:{PURPLE}}}.h{{fill:{PINK}}}.k{{fill:{CYAN}}}.d{{fill:{COMMENT}}}.b{{font-weight:700}}",
           # arte aparece linha a linha; uma "luz" varre a imagem em loop
           ".row{opacity:0;animation:in .25s forwards}@keyframes in{to{opacity:1}}",
           ".scan{animation:scan 4s linear infinite}@keyframes scan{from{transform:translateY(0)}to{transform:translateY(%dpx)}}" % (len(lines) * LH),
           f".cur{{fill:{FG};animation:blink 1s step-end infinite}}@keyframes blink{{50%{{opacity:0}}}}",
           art_css, "</style>",
           f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>',
           f'<path d="M1 38 H{W-1}" stroke="{BORDER}"/>',
           '<circle cx="22" cy="19" r="6" fill="#ff5555"/><circle cx="42" cy="19" r="6" fill="#f1fa8c"/><circle cx="62" cy="19" r="6" fill="#50fa7b"/>',
           f'<text x="{W/2}" y="24" text-anchor="middle" class="t d" style="font-size:13px">{USER}@{HOST}: ~</text>',
           prompt(24, 64, "fetch")]

    # arte
    ax, ay = 24, 120
    out.append("<g>")
    for i, spans in enumerate(lines):
        tsp = "".join(f'<tspan class="c{c}">{escape(s)}</tspan>' for c, s in spans)
        out.append(f'<text x="{ax}" y="{ay + i*LH}" class="a row" textLength="{COLS*CW}" '
                   f'lengthAdjust="spacing" style="animation-delay:{i*0.04:.2f}s">{tsp}</text>')
    out.append(f'<rect class="scan" x="{ax}" y="{ay-LH}" width="{COLS*CW}" height="3" fill="{PURPLE}" opacity=".25"/>')
    out.append("</g>")

    # info
    x, y = ax + COLS * CW + 30, 96
    out.append(f'<text x="{x}" y="{y}" class="t"><tspan class="u b">{USER}</tspan><tspan class="d">@</tspan><tspan class="h b">{HOST}</tspan></text>')
    out.append(f'<text x="{x}" y="{y+20}" class="t d">{"-"*len(USER+HOST+"@")}</text>')
    y += 42
    for k, v in INFO:
        out.append(f'<text x="{x}" y="{y}" class="t"><tspan class="k">{k}</tspan><tspan class="d">: </tspan>{escape(v)}</text>')
        y += 22

    def section(title, y):
        out.append(f'<text x="{x}" y="{y}" class="t h b">{title}</text>')
        out.append(f'<text x="{x}" y="{y+18}" class="t d">{"-"*len(title)}</text>')
        return y + 40

    y = section("about", y + 14)
    for l in ABOUT:
        out.append(f'<text x="{x}" y="{y}" class="t">{escape(l)}</text>'); y += 22

    y = section("stack", y + 14) - 12
    for i, (name, slug) in enumerate(STACK):
        px, py = x + (i % 3) * 158, y + (i // 3) * 38
        out.append(f'<rect x="{px}" y="{py}" width="150" height="30" rx="7" fill="#21222c" stroke="{BORDER}"/>')
        out.append(f'<g transform="translate({px+9} {py+7}) scale(0.6667)"><path fill="{PURPLE}" d="{icon(slug, PURPLE)}"/></g>')
        out.append(f'<text x="{px+34}" y="{py+20}" class="p">{name}</text>')
    y += (len(STACK) + 2) // 3 * 38 + 26

    y = section("contacts", y)
    for k, v in CONTACTS:
        out.append(f'<text x="{x}" y="{y}" class="t"><tspan class="k">{k}</tspan><tspan class="d">: </tspan>{escape(v)}</text>'); y += 22

    out.append(prompt(24, H - 24, '<tspan class="cur">█</tspan>'))
    out.append("</svg>")
    open("assets/terminal.svg", "w").write("\n".join(out))
    print("ok -> assets/terminal.svg, height usado:", y)


main()
