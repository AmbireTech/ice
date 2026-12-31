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
DISCS = P["magnets"]["discs"]
RED, GREY = "#d3202c", "#c9ccd2"


def plan():
    s = f'<svg viewBox="-1 -1 {X1 - X0 + 2:.1f} {Y1 - Y0 + 2:.1f}" width="150mm">'
    s += f'<rect width="{X1 - X0:.2f}" height="{Y1 - Y0:.2f}" rx="1" fill="#4a2a86"/>'
    m = P["male"]["outline"]
    s += (f'<rect x="{m[0] - X0:.2f}" y="{m[1] - Y0:.2f}" width="{m[2] - m[0]:.2f}" height="{m[3] - m[1]:.2f}" rx="{(m[3] - m[1]) / 2:.2f}" fill="#17181c"/>'
          f'<text x="{(m[0] + m[2]) / 2 - X0:.2f}" y="{(m[1] + m[3]) / 2 - Y0 + .5:.2f}" font-size="1.5" fill="#fff" text-anchor="middle">J_PACK</text>'
          f'<text x="{(X1 - X0) / 2:.2f}" y="2.8" font-size="1.5" fill="#fff" text-anchor="middle">AMBIRE ICE BATTERY PACK v4 (TOP)</text>')
    for i, d in enumerate(DISCS):
        up, x, y = d["pole"] > 0, d["x"] - X0, d["y"] - Y0
        s += (f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{d["d"] / 2}" fill="{RED if up else GREY}" stroke="#fff" stroke-width=".15"/>'
              f'<text x="{x:.2f}" y="{y + .6:.2f}" font-size="1.8" font-weight="700" fill="{"#fff" if up else "#111"}" text-anchor="middle">{"UP" if up else "DN"}</text>'
              f'<text x="{x + (4 if i < 3 else -4):.2f}" y="{y + .5:.2f}" font-size="1.5" fill="#fff" text-anchor="{"start" if i < 3 else "end"}">{"WE"[i // 3]}{i % 3 + 1}</text>')
    return s + "</svg>"


def side(words):
    red, glue, board = words
    s = '<svg viewBox="0 0 100 19" width="150mm" font-size="3">'
    s += f'<rect x="4" y="13" width="92" height="3" fill="#4a2a86"/><text x="50" y="15.4" fill="#fff" text-anchor="middle" font-size="2.4">{board}</text>'
    for x, up in ((12, 1), (36, 0), (60, 1)):
        s += (f'<rect x="{x}" y="12.4" width="18" height=".6" fill="#e8b400"/><rect x="{x}" y="8.4" width="18" height="4" fill="{GREY}"/>'
              f'<rect x="{x}" y="{8.4 if up else 11.4}" width="18" height="1" fill="{RED}"/>'
              f'<text x="{x + 9}" y="6.6" text-anchor="middle">{"UP" if up else "DN"}</text>')
    s += f'<text x="80" y="8.8" fill="{RED}">{red}</text><text x="80" y="12.4" fill="#9a7400">{glue}</text>'
    return s + "</svg>"


EN = ("Gluing the 6 magnets on the battery pack board", [
    "<b>Never heat the magnets.</b> No reflow, no hot air, no soldering near them after gluing. They lose their force above 80 °C. Do this step last, after all soldering, cleaning and drying.",
    "Parts for one board: 6 disc magnets, 6 x 1 mm, Eclipse Magnetics N838 (MAG_W1, W2, W3, E1, E2, E3).",
    "<b>Mark the poles.</b> Let the magnets stick together in one stack: all north poles then face the same way. Find the north end with a gaussmeter, a pole finder, or a magnet whose pole is marked. Paint the north face of every magnet red with a marker, one after another from the same end.",
    "Clean the six white circles and the magnets with isopropyl alcohol. Let them dry.",
    "Mix a two-part epoxy that cures at room temperature: 3M Scotch-Weld DP420 or an equal one. No instant glue (cyanoacrylate), no tape. Put a small drop, about 2 mm wide, in the middle of the circle.",
    "<b>First the four outer magnets</b> (W1, W3, E1, E3), <b>red face UP</b>. Press each flat for 5 seconds, centred on its circle. Glue under it at most 0.05 mm thick, none on top, none past the board's edge. Let it set until they cannot move.",
    "<b>Then the two middle magnets</b> (W2, E2), <b>red face DOWN</b>. Their neighbours pull them sideways: hold them with a plastic or wooden tool, not steel, until the glue has set.",
    "Let the glue cure fully at room temperature, at most 40 °C, for the time on its datasheet.",
], "Check on every board", [
    "Hold the marked reference magnet over each magnet, its red face down: over UP it is pushed off, over DN it is pulled on.",
    "Each magnet covers its white circle, lies flat, and is no more than 0.2 mm off centre. Its top is at most 1.15 mm above the board. Nothing past the board's edge.",
    "Push each magnet sideways with a plastic tool, about 1 kg: it must not move.",
    "Send photos of the first board, top and side view, and wait for our yes.",
], "Pack the boards at least 15 mm apart, or with a steel sheet between: they pull each other.", ("red = north", "glue", "board, TOP side up"))
ZH = ("电池包电路板：粘贴6颗磁铁", [
    "<b>严禁加热磁铁。</b>不过回流焊，不用热风，粘好后不得在附近焊接。温度超过80 °C磁铁会退磁。此工序放在最后：所有焊接、清洗、烘干完成之后。",
    "每块板用料：6颗圆形磁铁，6 x 1 mm，Eclipse Magnetics N838（MAG_W1、W2、W3、E1、E2、E3）。",
    "<b>标记磁极。</b>让磁铁自然吸成一摞，此时所有N极朝向同一端。用高斯计、磁极笔或已标记磁极的磁铁找出N极端。从同一端开始，逐颗用记号笔把N极面涂红。",
    "用异丙醇清洁六个白圈和磁铁，晾干。",
    "使用室温固化的双组份环氧胶：3M Scotch-Weld DP420或同等产品。禁止使用瞬干胶（502/氰基丙烯酸酯），禁止使用胶带。在白圈中心点一小滴，直径约2 mm。",
    "<b>先粘外侧四颗</b>（W1、W3、E1、E3），<b>红面朝上</b>。对准白圈，压平5秒。磁铁下胶厚不超过0.05 mm，磁铁上面无胶，胶不得超出板边。等胶固定、磁铁不能移动后再进行下一步。",
    "<b>再粘中间两颗</b>（W2、E2），<b>红面朝下</b>。相邻磁铁会把它吸向旁边：用塑料或木质工具（不要用钢制工具）固定，直到胶凝固。",
    "按胶水规格书的时间在室温下完全固化，温度不超过40 °C。",
], "每块板都要检查", [
    "用标记好的基准磁铁，红面朝下，靠近每颗磁铁：UP位置应相斥，DN位置应相吸。",
    "每颗磁铁盖住白圈，平贴，偏心不超过0.2 mm。磁铁顶面高出板面不超过1.15 mm。任何东西不得超出板边。",
    "用塑料工具从侧面推每颗磁铁，约1 kg力：不得移动。",
    "先拍首板的正面和侧面照片发给我们，等我们确认后再继续。",
], "包装时板与板之间相隔至少15 mm，或中间放铁片：它们会互相吸住。", ("红色 = N极", "胶", "电路板，顶面朝上"))


def page(lang, title, steps, check, checks, packing, words):
    li = lambda items: "".join(f"<li>{t}</li>" for t in items)
    return (f'<section lang="{lang}"><h1>{title}</h1><div class="fig">{plan()}</div><div class="fig">{side(words)}</div>'
            f"<ol>{li(steps)}</ol><h2>{check}</h2><ol>{li(checks)}</ol><p>{packing}</p></section>")


html = ("<!doctype html><meta charset=utf-8><style>@page{size:A4;margin:11mm 14mm}body{font:10.4pt/1.33 Helvetica,'PingFang SC',sans-serif;margin:0}"
        "section{break-after:page}section:last-child{break-after:auto}h1{font-size:16pt;margin:0 0 3mm}h2{font-size:12pt;margin:3mm 0 1mm}"
        ".fig{text-align:center;margin:0 0 2mm}ol{margin:0;padding-left:6mm}li{margin:0 0 1mm}p{margin:2mm 0 0}</style>" + page("en", *EN) + page("zh", *ZH))
with tempfile.TemporaryDirectory() as tmp:
    src, pdf = pathlib.Path(tmp) / "i.html", HERE / "WORK-INSTRUCTION.pdf"
    src.write_text(html, encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", f"--user-data-dir={tmp}/chrome", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", src.as_uri()],
                   check=True, timeout=60, capture_output=True, text=True)
print(f"wrote {pdf}")
