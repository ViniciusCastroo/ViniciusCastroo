"""Gera assets/terminal.svg: terminal estilo neofetch com o Batman em ASCII.
Uso: python3 gen.py  (precisa de Pillow e internet p/ baixar os ícones)"""
import re, urllib.request
from html import escape
from PIL import Image, ImageEnhance, ImageSequence

# --- preto e vermelho ---
BG, BORDER, FG, COMMENT = "#0b0b0b", "#3a0d0d", "#e8e8e8", "#6b6b6b"
PURPLE, PINK, CYAN, GREEN = "#ff3b3b", "#e50914", "#d14545", "#ff3b3b"   # nomes antigos, cores novas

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
RAMP = " .:-=+*#%@"
NCOLORS = 12
CROP = (90, 20, 310, 285)            # recorte do GIF (400x300): só o Batman                 # escuro -> claro


def ascii_art(path):
    """Retorna (quadros, css, ms_por_quadro). Cada quadro = linhas de (cor, texto)."""
    gif = Image.open(path)
    ms = gif.info.get("duration", 100)
    imgs = [f.convert("RGB").crop(CROP) for f in ImageSequence.Iterator(gif)]
    rows = round(COLS * imgs[0].height / imgs[0].width * CW / LH)
    imgs = [ImageEnhance.Brightness(im.resize((COLS, rows))).enhance(1.4) for im in imgs]
    pal_img = imgs[len(imgs) // 2].quantize(NCOLORS)       # paleta única p/ todos
    colors = pal_img.getpalette()[:NCOLORS * 3]
    frames = []
    for im in imgs:
        pal = im.quantize(palette=pal_img, dither=Image.Dither.NONE)
        gray = im.convert("HSV").getchannel("V").point(lambda v: int(255 * (v / 255) ** 0.6))  # vermelho conta como claro; gamma realça o cinza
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
        frames.append(lines)
    css = "".join(f".c{i}{{fill:#{colors[3*i]:02x}{colors[3*i+1]:02x}{colors[3*i+2]:02x}}}"
                  for i in range(NCOLORS))
    return frames, css, ms


def icon(slug, color):
    url = f"https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/{slug}.svg"
    svg = urllib.request.urlopen(url, timeout=10).read().decode()
    return re.search(r'<path d="([^"]+)"', svg)[1]


def prompt(x, y, tail=""):
    return (f'<text x="{x}" y="{y}" class="t"><tspan class="u b">{USER}</tspan>'
            f'<tspan class="d">@</tspan><tspan class="h b">{HOST}</tspan>'
            f'<tspan class="d">:~$ </tspan>{tail}</text>')


def main():
    frames, art_css, ms = ascii_art("assets/batman.gif")
    n, total = len(frames), len(frames) * ms / 1000
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{USER}@{HOST} terminal">',
           "<style>",
           "text{font-family:'JetBrains Mono','Fira Code',Consolas,Menlo,'DejaVu Sans Mono',monospace;white-space:pre}",
           f".t{{font-size:15px;fill:{FG}}}.a{{font-size:8px;font-weight:700}}",
           f".p{{font-size:13px;fill:{FG};font-family:ui-sans-serif,system-ui,'Segoe UI',sans-serif;font-weight:600}}",
           f".u{{fill:{PURPLE}}}.h{{fill:{PINK}}}.k{{fill:{CYAN}}}.d{{fill:{COMMENT}}}.b{{font-weight:700}}",
           # arte aparece linha a linha; uma "luz" varre a imagem em loop
           # cada quadro fica visível 1/n do ciclo, com atraso i*ms
           f".fr{{visibility:hidden;animation:fr {total:.2f}s step-end infinite}}.f0{{visibility:visible}}",
           f"@keyframes fr{{0%{{visibility:visible}}{100/n:.3f}%{{visibility:hidden}}100%{{visibility:hidden}}}}",
           f".cur{{fill:{FG};animation:blink 1s step-end infinite}}@keyframes blink{{50%{{opacity:0}}}}",
           art_css, "</style>",
           f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>',
           f'<path d="M1 38 H{W-1}" stroke="{BORDER}"/>',
           '<circle cx="22" cy="19" r="6" fill="#e50914"/><circle cx="42" cy="19" r="6" fill="#7a0c0c"/><circle cx="62" cy="19" r="6" fill="#3a3a3a"/>',
           f'<text x="{W/2}" y="24" text-anchor="middle" class="t d" style="font-size:13px">{USER}@{HOST}: ~</text>',
           prompt(24, 64, "fetch")]

    # arte
    ax, ay = 24, 96
    for f, lines in enumerate(frames):
        out.append(f'<g class="fr{" f0" if f == 0 else ""}" style="animation-delay:{f*ms/1000:.2f}s">')
        for i, spans in enumerate(lines):
            tsp = "".join(f'<tspan class="c{c}">{escape(t)}</tspan>' for c, t in spans)
            out.append(f'<text x="{ax}" y="{ay + i*LH}" class="a" textLength="{COLS*CW}" '
                       f'lengthAdjust="spacing">{tsp}</text>')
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
        out.append(f'<rect x="{px}" y="{py}" width="150" height="30" rx="7" fill="#151515" stroke="{BORDER}"/>')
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
