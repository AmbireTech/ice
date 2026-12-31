#!/usr/bin/env python3
"""WORK-INSTRUCTION.pdf for JLC: how to glue the pack board's magnets, page 1 English, page 2 Chinese.

    python3 pack/order-notes/makeInstruction.py     (from hardware/ambire-hw; needs Google Chrome)

The picture is drawn from the model (docs/v4/enclosure/enclosure.json), so it follows the board.
"""
import json
import pathlib
import subprocess
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
P = json.loads((HERE.parents[1] / "docs/v4/enclosure/enclosure.json").read_text(encoding="utf-8"))["pack"]
X0, Y0, X1, Y1 = P["board"]
MAGS = P["magnets"]["pack"]
RED, GREY = "#d3202c", "#c9ccd2"


def plan():
    s = f'<svg viewBox="-1 -1 {X1 - X0 + 2:.1f} {Y1 - Y0 + 2:.1f}" width="128mm">'
    s += f'<rect width="{X1 - X0:.2f}" height="{Y1 - Y0:.2f}" rx="1" fill="#4a2a86"/>'
    m = P["male"]["outline"]
    s += (f'<rect x="{m[0] - X0:.2f}" y="{m[1] - Y0:.2f}" width="{m[2] - m[0]:.2f}" height="{m[3] - m[1]:.2f}" rx="{(m[3] - m[1]) / 2:.2f}" fill="#17181c"/>'
          f'<text x="{(m[0] + m[2]) / 2 - X0:.2f}" y="{(m[1] + m[3]) / 2 - Y0 + .5:.2f}" font-size="1.5" fill="#fff" text-anchor="middle">J_PACK</text>'
          f'<text x="{(X1 - X0) / 2:.2f}" y="2.8" font-size="1.5" fill="#fff" text-anchor="middle">AMBIRE ICE BATTERY PACK v4 (TOP)</text>')
    for d in MAGS:
        up, west, x, y = d["pole"] > 0, d["x"] < 24, d["x"] - X0, d["y"] - Y0
        s += (f'<rect x="{x - d["w"] / 2:.2f}" y="{y - d["l"] / 2:.2f}" width="{d["w"]}" height="{d["l"]}" fill="{RED if up else GREY}" stroke="#fff" stroke-width=".15"/>'
              f'<text x="{x:.2f}" y="{y + .8:.2f}" font-size="2.2" font-weight="700" fill="{"#fff" if up else "#111"}" text-anchor="middle">{"UP" if up else "DN"}</text>'
              f'<text x="{x + (-1 if west else 1) * 1.9:.2f}" y="{y - d["l"] / 2 - .8:.2f}" font-size="1.5" fill="#fff" text-anchor="{"start" if west else "end"}">{"MAG_W" if west else "MAG_E"}</text>')
    return s + "</svg>"


def side(words):
    red, glue, board = words
    s = '<svg viewBox="0 0 100 17" width="128mm" font-size="3">'
    s += f'<rect x="4" y="13" width="92" height="3" fill="#4a2a86"/><text x="50" y="15.4" fill="#fff" text-anchor="middle" font-size="2.4">{board}</text>'
    for x, up in ((6, 1), (68, 0)):
        s += (f'<rect x="{x}" y="12.5" width="26" height=".5" fill="#e8b400"/><rect x="{x}" y="5" width="26" height="7.5" fill="{GREY}"/>'
              f'<rect x="{x}" y="{5 if up else 11.3}" width="26" height="1.2" fill="{RED}"/>'
              f'<text x="{x + 13}" y="3.6" text-anchor="middle">{"MAG_W: UP" if up else "MAG_E: DN"}</text>')
    s += f'<text x="50" y="7.4" fill="{RED}" text-anchor="middle">{red}</text><text x="50" y="11.8" fill="#9a7400" text-anchor="middle">{glue}</text>'
    return s + "</svg>"


EN = ("Gluing the 2 magnets on the battery pack board", [
    "<b>Never put the magnets through the oven.</b> No reflow, no hot air, no soldering near them after gluing: they and the glue would be ruined. Do this step last, after all soldering, cleaning and drying.",
    "Parts for one board: 2 block magnets, 10 x 5 x 1.9 mm, Standex-Meder NDFEB 10X5X1.9MM (MAG_W and MAG_E).",
    "<b>Mark the poles.</b> Let the magnets stick together in one stack, large face on large face: all north poles then face the same way. Find the north end with a gaussmeter, a pole finder, or a magnet whose pole is marked. Paint the north face of every magnet red with a marker, one after another from the same end. Keep one marked magnet as the <b>reference</b>.",
    "Clean the two white outlines and the magnets with isopropyl alcohol. Let them dry.",
    "Mix a two-part epoxy: 3M Scotch-Weld DP420 or an equal one. No instant glue (cyanoacrylate), no tape. <b>This glue carries the pack</b>: put a line of it along the middle of the outline, enough to wet the magnet's whole face.",
    "Set MAG_W with the <b>red face UP</b> and MAG_E with the <b>red face DOWN</b>, each centred on its outline, the long side along the board's short edge. Press flat for 5 seconds. Glue under it at most 0.05 mm thick. A bead round its foot is welcome, at most 0.3 mm wide and 0.5 mm high. None on top of the magnet, none past the board's edge.",
    "Do not move the board until the glue has set. Then let it cure fully for the time on its datasheet, at most 60 °C.",
], "Check on every board, after the full cure", [
    "<b>Pole.</b> Hold the reference magnet over each magnet, its red face down: over MAG_W (UP) it is pushed off, over MAG_E (DN) it is pulled on.",
    "<b>Glue.</b> Put one layer of adhesive tape on the magnet, let the reference magnet snap onto it flat (over MAG_W its red face up, over MAG_E its red face down), and pull it straight off. That takes about 1 kg, more than twice what the pack ever puts on the glue. The board's magnet must not move.",
    "Each magnet covers its white outline, lies flat, and is no more than 0.2 mm off centre. Its top is 1.8 to 2.05 mm above the board. Nothing past the board's edge.",
    "Send photos of the first board, top and side view, and wait for our yes.",
], "Pack the boards at least 20 mm apart, or with a steel sheet between: they pull each other.", ("red = north", "glue", "board, TOP side up"))
ZH = ("电池包电路板：粘贴2颗磁铁", [
    "<b>磁铁严禁过炉。</b>不过回流焊，不用热风，粘好后不得在附近焊接，否则磁铁和胶都会损坏。此工序放在最后：所有焊接、清洗、烘干完成之后。",
    "每块板用料：2颗方形磁铁，10 x 5 x 1.9 mm，Standex-Meder NDFEB 10X5X1.9MM（MAG_W和MAG_E）。",
    "<b>标记磁极。</b>让磁铁大面对大面自然吸成一摞，此时所有N极朝向同一端。用高斯计、磁极笔或已标记磁极的磁铁找出N极端。从同一端开始，逐颗用记号笔把N极面涂红。留一颗标记好的磁铁作为<b>基准磁铁</b>。",
    "用异丙醇清洁两个白框和磁铁，晾干。",
    "使用双组份环氧胶：3M Scotch-Weld DP420或同等产品。禁止使用瞬干胶（502/氰基丙烯酸酯），禁止使用胶带。<b>电池包的重量由此胶承受</b>：沿白框中线涂一条，胶量须能铺满磁铁整个底面。",
    "MAG_W<b>红面朝上</b>，MAG_E<b>红面朝下</b>，对准白框居中，长边与板的短边平行。压平5秒。磁铁下胶厚不超过0.05 mm。磁铁底部四周可以有一圈胶，宽不超过0.3 mm，高不超过0.5 mm。磁铁上面无胶，胶不得超出板边。",
    "胶凝固前不得移动电路板。之后按胶水规格书的时间完全固化，温度不超过60 °C。",
], "完全固化后，每块板都要检查", [
    "<b>磁极。</b>基准磁铁红面朝下，靠近每颗磁铁：MAG_W（UP）处应相斥，MAG_E（DN）处应相吸。",
    "<b>粘接。</b>在磁铁上贴一层胶带，让基准磁铁平整吸上（MAG_W处红面朝上，MAG_E处红面朝下），再垂直拉开。约需1 kg力，是电池包实际受力的两倍以上。板上的磁铁不得移动。",
    "每颗磁铁盖住白框，平贴，偏心不超过0.2 mm。磁铁顶面高出板面1.8至2.05 mm。任何东西不得超出板边。",
    "先拍首板的正面和侧面照片发给我们，等我们确认后再继续。",
], "包装时板与板之间相隔至少20 mm，或中间放铁片：它们会互相吸住。", ("红色 = N极", "胶", "电路板，顶面朝上"))


def page(lang, title, steps, check, checks, packing, words):
    li = lambda items: "".join(f"<li>{t}</li>" for t in items)
    return (f'<section lang="{lang}"><h1>{title}</h1><div class="fig">{plan()}</div><div class="fig">{side(words)}</div>'
            f"<ol>{li(steps)}</ol><h2>{check}</h2><ol>{li(checks)}</ol><p>{packing}</p></section>")


html = ("<!doctype html><meta charset=utf-8><style>@page{size:A4;margin:11mm 14mm}body{font:9.8pt/1.3 Helvetica,'PingFang SC',sans-serif;margin:0}"
        "section{break-after:page}section:last-child{break-after:auto}h1{font-size:16pt;margin:0 0 3mm}h2{font-size:12pt;margin:3mm 0 1mm}"
        ".fig{text-align:center;margin:0 0 2mm}ol{margin:0;padding-left:6mm}li{margin:0 0 1mm}p{margin:2mm 0 0}</style>" + page("en", *EN) + page("zh", *ZH))
with tempfile.TemporaryDirectory() as tmp:
    src, pdf = pathlib.Path(tmp) / "i.html", HERE / "WORK-INSTRUCTION.pdf"
    src.write_text(html, encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", f"--user-data-dir={tmp}/chrome", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", src.as_uri()],
                   check=True, timeout=60, capture_output=True, text=True)
print(f"wrote {pdf}")
