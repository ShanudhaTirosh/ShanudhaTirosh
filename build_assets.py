#!/usr/bin/env python3
"""Build the banner and small icons in assets/.

Setup:  npm i --no-save devicon simple-icons @fontsource/unbounded @fontsource/sora
        pip install fonttools brotli
Usage:  python3 scripts/build_assets.py [path/to/node_modules]
Add an icon: add a line to TILES, re-run, then use assets/icons-small/<file>.svg in the README.
"""
import base64, io, pathlib, re, sys
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
NM = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "node_modules"
OUT = ROOT / "assets"

NIGHT, CARD, ORANGE, PEACH, CREAM = "#151515", "#282828", "#FF922B", "#FFD8A8", "#F8F9FA"


def font(family, weight, text, path=None):
    src = NM / f"@fontsource/{family}/files/{family}-latin-{weight}-normal.woff2"
    f = TTFont(src)
    o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["kern"]
    s = subset.Subsetter(o); s.populate(text=text); s.subset(f)
    f.flavor = "woff2"; b = io.BytesIO(); f.save(b)
    if path:
        path.write_bytes(b.getvalue())
    d = base64.b64encode(b.getvalue()).decode()
    return f"@font-face{{font-family:{family};font-weight:{weight};src:url(data:font/woff2;base64,{d})}}"


GLYPHS = {  # 5 x 7 pixel letters, the same 7 rows as a GitHub contribution graph
    "S": ["#####", "#....", "#....", "#####", "....#", "....#", "#####"],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
}


def grid(x0, y0, step, size):
    """STX spelled out in contribution cells, with a glow that travels left to right."""
    word = [".".join(GLYPHS[c][r] for c in "STX") for r in range(7)]
    out = ""
    for r in range(7):
        row = "." + word[r] + ".."
        for c, ch in enumerate(row):
            x, y = x0 + c * step, y0 + r * step
            if ch == "#":
                out += f'<rect class="on" style="animation-delay:{c * .12:.2f}s" x="{x}" y="{y}" width="{size}" height="{size}" rx="5" fill="{ORANGE}"/>'
            else:
                out += f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="5" fill="{["#222222", "#2A2A2A", "#222222", "#33291F"][(r * 5 + c * 3) % 4]}"/>'
    return out


def banner():
    tagline = "- DIGITAL EMPIRE STUDIO -"
    css = font("unbounded", 800, "Shanudha Tirosh") + font("sora", 600, tagline)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 260" width="1200" height="260" role="img" aria-label="Shanudha Tirosh, STX Enterprises. Digital Empire Studio.">
<title>Shanudha Tirosh, STX Enterprises</title>
<style>{css}
.n{{font:800 66px unbounded,'Arial Black',sans-serif;letter-spacing:-2px;fill:{CREAM}}}
.tag{{font:600 24px sora,'Segoe UI',Arial,sans-serif;letter-spacing:.5px;fill:{ORANGE}}}
.on{{animation:on 4.5s ease-in-out infinite}}
@keyframes on{{0%,55%,100%{{fill:{ORANGE}}}20%{{fill:{PEACH}}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect width="1200" height="260" rx="16" fill="{NIGHT}"/>
{grid(610, 37, 27, 22)}
<text class="n" x="46" y="92">Shanudha</text><text class="n" x="46" y="162">Tirosh</text>
<text class="tag" x="50" y="214">{tagline}</text></svg>'''


# (file, label, source). Source: "d:<devicon>" full colour, or "s:<simple-icons>:<hex>" single colour.
TILES = [
    ("android", "Android", "d:android"), ("kotlin", "Kotlin", "d:kotlin"), ("compose", "Compose", "d:jetpackcompose"),
    ("flutter", "Flutter", "d:flutter"), ("magisk", "Magisk", "s:magisk:00AF9C"),
    ("rust", "Rust", "s:rust:FF9A5C"), ("cplusplus", "C++", "d:cplusplus"), ("electron", "Electron", "s:electron:9FEAF9"), ("tauri", "Tauri", "d:tauri"),
    ("react", "React", "d:react"), ("nextjs", "Next.js", "s:nextdotjs:FFFFFF"), ("vite", "Vite", "d:vitejs"), ("javascript", "JavaScript", "d:javascript"),
    ("html5", "HTML", "d:html5"), ("css3", "CSS", "d:css3"), ("nodejs", "Node.js", "d:nodejs"), ("laravel", "Laravel", "d:laravel"), ("python", "Python", "d:python"),
    ("supabase", "Supabase", "d:supabase"), ("firebase", "Firebase", "d:firebase"), ("postgresql", "Postgres", "d:postgresql"), ("mongodb", "MongoDB", "d:mongodb"),
    ("actions", "Actions", "d:githubactions"), ("docker", "Docker", "d:docker"), ("coolify", "Coolify", "s:coolify:B48CFF"), ("linux", "Linux", "d:linux"),
    ("nginx", "Nginx", "s:nginx:19C15F"), ("bash", "Bash", "s:gnubash:FFFFFF"), ("git", "Git", "d:git"),
    ("aws", "AWS", "d:amazonwebservices"), ("googlecloud", "Google Cloud", "d:googlecloud"), ("vercel", "Vercel", "s:vercel:FFFFFF"),
    ("railway", "Railway", "s:railway:FFFFFF"), ("koyeb", "Koyeb", "s:koyeb:FFFFFF"), ("cloudflare", "Cloudflare", "d:cloudflare"), ("netlify", "Netlify", "s:netlify:32E6E2"),
    ("arduino", "Arduino", "d:arduino"), ("esp8266", "ESP8266", "s:espressif:FF5B52"), ("mqtt", "MQTT", "s:mqtt:C77DFF"), ("figma", "Figma", "d:figma"),
    ("website", "Website", "globe"), ("email", "Email", "s:gmail:FF6B5E"), ("linkedin", "LinkedIn", "d:linkedin"), ("telegram", "Telegram", "s:telegram:41B8EE"),
    ("whatsapp", "WhatsApp", "s:whatsapp:25D366"), ("discord", "Discord", "s:discord:8C96FF"), ("youtube", "YouTube", "s:youtube:FF3B3B"),
    ("tiktok", "TikTok", "s:tiktok:FFFFFF"), ("facebook", "Facebook", "s:facebook:4C9BFF"), ("codepen", "CodePen", "codepen"),
]
DRAWN = {
    "globe": '<g fill="none" stroke="#FF922B" stroke-width="1.8"><circle cx="12" cy="12" r="10"/><ellipse cx="12" cy="12" rx="4.4" ry="10"/><path d="M2 12h20M4 6.6h16M4 17.4h16"/></g>',
    "codepen": '<g fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"><path d="M12 2 22 8.7v6.6L12 22 2 15.3V8.7ZM12 2v6.6M12 15.4V22M2 8.7l10 6.7 10-6.7M2 15.3l10-6.7 10 6.7"/></g>',
}


def glyph(src):
    if src in DRAWN:
        vb, body = "0 0 24 24", DRAWN[src]
    elif src[0] == "d":
        n = src[2:]
        raw = (NM / f"devicon/icons/{n}/{n}-original.svg").read_text()
        vb = re.search(r'viewBox="([^"]+)"', raw).group(1)
        body = re.search(r"<svg[^>]*>(.*)</svg>", raw, re.S).group(1)
        if n == "amazonwebservices":
            body = re.sub("#252f3e", "#FFFFFF", body, flags=re.I)
    else:
        _, n, hexa = src.split(":")
        raw = (NM / f"simple-icons/icons/{n}.svg").read_text()
        vb, body = "0 0 24 24", f'<path fill="#{hexa}" d="{re.search(chr(60) + "path d=" + chr(34) + "([^" + chr(34) + "]+)", raw).group(1)}"/>'
    return f'<svg x="10" y="10" width="28" height="28" viewBox="{vb}" xmlns:xlink="http://www.w3.org/1999/xlink">{body}</svg>'


def tile(label, src):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48" role="img" aria-label="{label}"><title>{label}</title>'
            f'<rect width="48" height="48" rx="11" fill="{CARD}"/>{glyph(src)}</svg>')


if __name__ == "__main__":
    for d in ("icons-small", "fonts"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    (OUT / "banner/stx.svg").write_text(banner())
    ascii_ = "".join(map(chr, range(32, 127)))
    font("sora", 600, ascii_, OUT / "fonts/sora-600.woff2")  # used by build_stats.py
    for f, label, src in TILES:
        (OUT / f"icons-small/{f}.svg").write_text(tile(label, src))
    print(f"built banner and {len(TILES)} icons")
