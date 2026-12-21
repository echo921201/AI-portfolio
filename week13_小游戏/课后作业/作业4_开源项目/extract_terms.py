# 开源项目改造 · 改动 3：用词性标注从课文里自动抽「专名 + 成语」
#
# 目的：游戏里的成语库是手写的 36 条，容易漏；让课文自己长出术语表。
# 运行：python extract_terms.py
import os
import sys
from collections import Counter

import jieba
import jieba.posseg as pseg

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

import weekpath  # noqa: E402

weekpath.load_env()

# 词性说明：nz = 其他专名，i = 成语/习语，n = 名词（看主角名）
KEEP_FLAGS = {"nz", "i", "l"}
EXTRA_TERMS = {"愚公", "智叟", "夸娥氏", "箕畚", "叩石垦壤", "寒暑易节"}


def main():
    text = open(weekpath.data_path("愚公移山.txt"), encoding="utf-8").read()
    pairs = list(pseg.cut(text))

    terms = []
    for w, flag in pairs:
        if flag in KEEP_FLAGS and len(w) >= 2:
            terms.append((w, flag))

    ctr = Counter(terms)
    print("词性标注总词数:", len(pairs))
    print("nz（专名）/ i（成语）/ l（习语）条目数:", len(ctr))
    print("\n按次数排序：")
    for (w, flag), n in ctr.most_common(25):
        print("  %-6s %-3s x%d" % (w, flag, n))

    # 对照：游戏里手写的成语库
    game_pool = ["山明水秀", "秀外慧中", "中流砥柱", "柱石之坚", "坚如磐石", "石破天惊",
                 "惊天动地", "地大物博", "博古通今", "今非昔比", "比翼双飞", "飞黄腾达",
                 "达官贵人", "人山人海", "海阔天空", "空前绝后", "后来居上", "上行下效",
                 "效犬马力", "力挽狂澜", "随心所欲", "欲擒故纵", "纵虎归山", "山高水长",
                 "长驱直入", "入木三分", "分秒必争", "争先恐后", "后生可畏", "畏首畏尾",
                 "尾大不掉", "掉以轻心", "心旷神怡", "怡然自得"]
    in_text = [w for (w, _f), _n in ctr.items() if w in game_pool]
    print("\n游戏库里「课文实际出现」的成语:", in_text or "（无）")
    print("课文中抽出的专名/术语候选:", [w for (w, f), _n in ctr.items() if w in EXTRA_TERMS or f == "nz"][:12])


if __name__ == "__main__":
    main()
