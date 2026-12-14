"""生成一张「看图写话」教学图片（自绘简笔画，无版权依赖）。

用于 W14 多模态预习：data/pic1.jpg
画面：公园里，一个孩子在树下看书，长椅旁边有一只小狗，天上有太阳。
运行：python make_pic.py
"""
import os
from PIL import Image, ImageDraw

W, H = 900, 640
img = Image.new("RGB", (W, H), "#eaf4ff")
d = ImageDraw.Draw(img)

# 天空 / 草地
d.rectangle([0, 420, W, H], fill="#cdeccd")
# 太阳
d.ellipse([700, 60, 820, 180], fill="#ffd75e", outline="#f0b400", width=4)
for a in range(0, 360, 45):
    import math
    x1 = 760 + 95 * math.cos(math.radians(a))
    y1 = 120 + 95 * math.sin(math.radians(a))
    x2 = 760 + 118 * math.cos(math.radians(a))
    y2 = 120 + 118 * math.sin(math.radians(a))
    d.line([x1, y1, x2, y2], fill="#f0b400", width=5)

# 三朵云
for cx, cy, r in [(150, 90, 38), (470, 70, 30), (610, 110, 26)]:
    d.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6], fill="#ffffff")
    d.ellipse([cx - r * 1.4, cy - r * 0.2, cx - r * 0.2, cy + r * 0.5], fill="#ffffff")
    d.ellipse([cx + r * 0.2, cy - r * 0.3, cx + r * 1.5, cy + r * 0.5], fill="#ffffff")

# 树
d.rectangle([205, 330, 250, 470], fill="#8b5a2b")          # 树干
d.ellipse([115, 230, 340, 400], fill="#4f9d76")             # 树冠
d.ellipse([150, 210, 300, 340], fill="#63b489")

# 长椅
d.rectangle([560, 390, 760, 410], fill="#b07a4a")           # 坐板
d.rectangle([570, 340, 750, 385], fill="#c08a58")           # 靠背
d.rectangle([580, 410, 596, 470], fill="#8b5a2b")           # 腿
d.rectangle([724, 410, 740, 470], fill="#8b5a2b")

# 孩子（坐着看书）
d.ellipse([392, 300, 452, 360], fill="#ffdfc4")             # 头
d.polygon([(404, 300), (440, 300), (422, 276)], fill="#3b3b3b")   # 头发
d.rectangle([400, 360, 444, 440], fill="#ff8a65")           # 身体
d.rectangle([366, 380, 404, 424], fill="#ffcc80")           # 手里的书
d.line([(370, 392), (400, 392)], fill="#8d6e63", width=3)
d.line([(370, 404), (400, 404)], fill="#8d6e63", width=3)
d.rectangle([404, 440, 420, 492], fill="#5c6bc0")           # 腿
d.rectangle([424, 440, 440, 492], fill="#5c6bc0")

# 小狗
d.ellipse([640, 440, 720, 500], fill="#d7a26b")             # 身体
d.ellipse([704, 424, 752, 472], fill="#d7a26b")             # 头
d.polygon([(714, 428), (722, 410), (730, 428)], fill="#b8874f")
d.ellipse([736, 442, 744, 450], fill="#3b3b3b")             # 眼
d.rectangle([652, 490, 664, 520], fill="#b8874f")           # 腿
d.rectangle([696, 490, 708, 520], fill="#b8874f")
d.line([(720, 470), (740, 460)], fill="#b8874f", width=5)   # 尾巴

# 小路
d.polygon([(330, 640), (560, 640), (470, 470), (420, 470)], fill="#e8dcc8")

# 标题
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pic1.jpg")
img.save(out, quality=92)
print("已生成:", out)
