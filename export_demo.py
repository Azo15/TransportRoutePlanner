"""Render fixed, synthetic scenarios using the original Java planner."""
from html import escape
from pathlib import Path
from subprocess import check_output
import sys
from tempfile import TemporaryDirectory

SOURCE = Path(__file__).with_name("TransportRoutePlanner.java")
NAMES = ("Merkez", "Sanayi", "Üniversite")
CSS = """body{max-width:900px;margin:auto;padding:24px;background:#0b1423;color:#eef6ff;font:16px/1.6 system-ui}
a{color:#79f4de}nav{display:flex;gap:14px;flex-wrap:wrap}pre{overflow:auto;background:#131f32;padding:16px;border-radius:10px}
img{display:block;width:100%;height:auto;margin-block:18px}h1{line-height:1.12}"""
SOURCE_URL = "https://github.com/Azo15/TransportRoutePlanner"


def chart(scores, winner):
    rows = []
    for index, (name, score) in enumerate(zip(NAMES, scores)):
        y = 130 + index * 82
        color = "#70f0d8" if name == winner else "#729adc"
        rows.append(f'<text x="36" y="{y + 22}">{name}</text>'
                    f'<rect x="180" y="{y}" width="{score * 96:.2f}" height="28" rx="5" fill="{color}"/>'
                    f'<text x="740" y="{y + 22}" text-anchor="end">{score:.3f} / 5</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 780 390" role="img" aria-labelledby="title">
<title id="title">Java planlayıcı puanları. İlk sırada {winner}.</title>
<rect width="780" height="390" rx="20" fill="#111f32"/>
<g fill="#eef6ff" font-family="system-ui,sans-serif" font-size="19">
<text x="36" y="57" font-size="30" font-weight="700">Ulaşım güzergâhı değerlendirmesi</text>
<text x="36" y="91" fill="#b3c5dc">Java çıktısı · Beş ölçütün toplam Softmax puanı</text>
{''.join(rows)}
</g></svg>'''


def export(destination):
    destination.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as classes:
        check_output(["javac", "-encoding", "UTF-8", "-d", classes, str(SOURCE)])
        for index, seed in enumerate((7, 21, 42), start=1):
            output = check_output(
                ["java", "-Dfile.encoding=UTF-8", "-cp", classes, SOURCE.stem, str(seed)],
                encoding="utf-8",
            )
            lines = output.strip().splitlines()
            weights = [list(map(float, line.split()[1:])) for line in lines[-5:-2]]
            if len(weights) != 3 or any(len(row) != 5 for row in weights):
                raise ValueError("Beklenmeyen Java çıktısı")
            scores = [sum(row) for row in weights]
            winner = lines[-1].split(": ", 1)[1]
            (destination / f"scenario-{index}.svg").write_text(chart(scores, winner), encoding="utf-8")
            links = " · ".join(f'<a href="{name}"{" aria-current=page" if i == index else ""}>Senaryo {i}</a>'
                               for i, name in enumerate(("index.html", "scenario-2.html", "scenario-3.html"), 1))
            html = f'''<!doctype html><html lang="tr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Transport Route Planner</title><style>{CSS}</style>
<main><h1>Transport Route Planner</h1>
<p>Salt okunur demo. Üç sentetik senaryo özgün Java uygulamasıyla önceden hesaplandı. Gerçek güzergâh veya belediye verisi kullanılmadı.</p>
<nav aria-label="Senaryo seç">{links}</nav>
<img src="scenario-{index}.svg" alt="Senaryo {index} mahalle puanları; ilk sırada {winner}">
<h2>Java program çıktısı</h2><pre>{escape(output)}</pre>
<p><a href="{SOURCE_URL}/tree/Azo1">Kaynak kodunu ve çalıştırma adımlarını aç ↗</a></p></main></html>'''
            name = "index.html" if index == 1 else f"scenario-{index}.html"
            (destination / name).write_text(html, encoding="utf-8")


if __name__ == "__main__":
    export(Path(sys.argv[1]))
