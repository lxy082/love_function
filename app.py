# app.py
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Pulsing Heart", layout="centered")

TEXT_LINE = st.secrets["HEART_TEXT"]

CANVAS_W = 640
CANVAS_H = 640
HEART_COLOR = "#87CEFA"  # 浅蓝色

html = f"""
<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <style>
    html, body {{
      margin: 0;
      padding: 0;
      background: #000;
    }}

    #page {{
      width: 100%;
      display: flex;
      justify-content: center;
      background: #000;
    }}

    #panel {{
      width: {CANVAS_W}px;
      display: flex;
      flex-direction: column;
      align-items: center;
      background: #000;
      padding: 8px 0 0 0;
    }}

    canvas {{
      display: block;
      background: #000;
      width: {CANVAS_W}px;
      height: {CANVAS_H}px;
      border: 0;
    }}

    /* 心跳文字：在爱心下方 */
    #beatText {{
      margin-top: 14px;
      margin-bottom: 6px;
      color: #ffffff;
      font-size: 18px;
      font-family: Arial, "Microsoft YaHei", sans-serif;
      letter-spacing: 0.5px;
      user-select: none;
      text-align: center;
      opacity: 0.7;
      transform: scale(1.0);
      text-shadow: 0 0 10px rgba(255,255,255,0.12);
    }}
  </style>
</head>

<body>
  <div id="page">
    <div id="panel">
      <canvas id="c" width="{CANVAS_W}" height="{CANVAS_H}"></canvas>
      <div id="beatText">{TEXT_LINE}</div>
    </div>
  </div>

  <script>
    const W = {CANVAS_W}, H = {CANVAS_H};
    const CX = W / 2, CY = H / 2;

    const COLOR = "{HEART_COLOR}";
    const BG = "#000";

    const IMAGE_ENLARGE = 11;

    // 节奏控制：越大越慢（推荐 60~100）
    const GENERATE_FRAMES = 80;

    // 播放速度：越小越慢（推荐 0.20~0.45）
    const STEP = 0.30;

    function heartFunction(t, shrinkRatio = IMAGE_ENLARGE) {{
      const x = 16 * Math.pow(Math.sin(t), 3);
      const y = -(15 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t));
      return {{
        x: x * shrinkRatio + CX,
        y: y * shrinkRatio + CY
      }};
    }}

    function scatterInside(x, y, beta = 0.15) {{
      const rx = -beta * Math.log(Math.random());
      const ry = -beta * Math.log(Math.random());
      const dx = rx * (x - CX);
      const dy = ry * (y - CY);
      return {{ x: x - dx, y: y - dy }};
    }}

    function shrink(x, y, ratio) {{
      const dx0 = x - CX, dy0 = y - CY;
      const force = -1 / Math.pow((dx0 * dx0 + dy0 * dy0), 0.6);
      const dx = ratio * force * dx0;
      const dy = ratio * force * dy0;
      return {{ x: x - dx, y: y - dy }};
    }}

    function curve(p) {{
      return (2 * (2 * Math.sin(3 * p))) / (2 * Math.PI);
    }}

    function calcPosition(x, y, ratio) {{
      const dx0 = x - CX, dy0 = y - CY;
      const force = 1 / Math.pow((dx0 * dx0 + dy0 * dy0), 0.520);
      const dx = ratio * force * dx0 + (Math.floor(Math.random() * 3) - 1);
      const dy = ratio * force * dy0 + (Math.floor(Math.random() * 3) - 1);
      return {{ x: x - dx, y: y - dy }};
    }}

    class Heart {{
      constructor(generateFrames = GENERATE_FRAMES) {{
        this.points = [];
        this.edgeDiffusion = [];
        this.centerDiffusion = [];
        this.allPoints = new Array(generateFrames);
        this.generateFrames = generateFrames;

        this.build(2000);
        for (let f = 0; f < generateFrames; f++) {{
          this.calcFrame(f);
        }}
      }}

      build(number) {{
        const baseSet = new Set();

        for (let i = 0; i < number; i++) {{
          const t = Math.random() * 2 * Math.PI;
          const p = heartFunction(t);
          baseSet.add((p.x | 0) + "," + (p.y | 0));
        }}

        this.points = Array.from(baseSet).map(s => {{
          const [x, y] = s.split(",").map(Number);
          return {{ x, y }};
        }});

        const edgeSet = new Set();
        for (const p of this.points) {{
          for (let i = 0; i < 3; i++) {{
            const q = scatterInside(p.x, p.y, 0.05);
            edgeSet.add((q.x | 0) + "," + (q.y | 0));
          }}
        }}
        this.edgeDiffusion = Array.from(edgeSet).map(s => {{
          const [x, y] = s.split(",").map(Number);
          return {{ x, y }};
        }});

        const centerSet = new Set();
        for (let i = 0; i < 10000; i++) {{
          const p = this.points[(Math.random() * this.points.length) | 0];
          const q = scatterInside(p.x, p.y, 0.17);
          centerSet.add((q.x | 0) + "," + (q.y | 0));
        }}
        this.centerDiffusion = Array.from(centerSet).map(s => {{
          const [x, y] = s.split(",").map(Number);
          return {{ x, y }};
        }});
      }}

      calcFrame(frame) {{
        // 让“心跳周期”按 GENERATE_FRAMES 平滑分布
        const phase = (frame / this.generateFrames) * 2 * Math.PI;

        const ratio = 25 * curve(phase);
        const haloRadius = Math.floor(4 + 6 * (1 + curve(phase)));
        const haloNumber = Math.floor(3000 + 4000 * Math.abs(Math.pow(curve(phase), 2)));

        const all = [];
        const haloSet = new Set();

        for (let i = 0; i < haloNumber; i++) {{
          const t = Math.random() * 2 * Math.PI;
          let p = heartFunction(t, 11.6);
          p = shrink(p.x, p.y, haloRadius);

          const key = (p.x | 0) + "," + (p.y | 0);
          if (!haloSet.has(key)) {{
            haloSet.add(key);
            let x = (p.x | 0) + ((Math.random() * 29) | 0) - 14;
            let y = (p.y | 0) + ((Math.random() * 29) | 0) - 14;
            const size = [1, 2, 2][(Math.random() * 3) | 0];
            all.push([x, y, size]);
          }}
        }}

        for (const p of this.points) {{
          const q = calcPosition(p.x, p.y, ratio);
          const size = 1 + ((Math.random() * 3) | 0);
          all.push([q.x, q.y, size]);
        }}

        for (const p of this.edgeDiffusion) {{
          const q = calcPosition(p.x, p.y, ratio);
          const size = 1 + ((Math.random() * 2) | 0);
          all.push([q.x, q.y, size]);
        }}

        for (const p of this.centerDiffusion) {{
          const q = calcPosition(p.x, p.y, ratio);
          const size = 1 + ((Math.random() * 2) | 0);
          all.push([q.x, q.y, size]);
        }}

        this.allPoints[frame] = all;
      }}
    }}

    const canvas = document.getElementById("c");
    const ctx = canvas.getContext("2d");
    const beatText = document.getElementById("beatText");

    const heart = new Heart(GENERATE_FRAMES);
    let frame = 0;

    function render() {{
      ctx.fillStyle = BG;
      ctx.fillRect(0, 0, W, H);

      const idx = Math.floor(frame) % GENERATE_FRAMES;
      const pts = heart.allPoints[idx];

      ctx.fillStyle = COLOR;
      for (let i = 0; i < pts.length; i++) {{
        const [x, y, s] = pts[i];
        ctx.fillRect(x, y, s, s);
      }}

      // 文字跟随“同一相位”闪烁/缩放（更慢、更柔和）
      const phase = (idx / GENERATE_FRAMES) * 2 * Math.PI;
      const beat = curve(phase);
      const t = (beat + 1) / 2;

      const opacity = 0.25 + 0.75 * t;
      const scale = 1.00 + 0.08 * t;

      beatText.style.opacity = opacity.toFixed(3);
      beatText.style.transform = `scale(${{scale.toFixed(3)}})`;

      frame += STEP;
      requestAnimationFrame(render);
    }}

    render();
  </script>
</body>
</html>
"""

components.html(html, height=CANVAS_H + 80, width=CANVAS_W + 20)


