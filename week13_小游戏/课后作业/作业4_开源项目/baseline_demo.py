# 开源项目改造 · jieba（中文分词）
#
# 基线脚本：装好 jieba 后跑一遍，确认原项目能用，并记录"改造前"的分词效果。
# 运行：python baseline_demo.py
#
# 依赖：pip install jieba（0.42.1，MIT）
import os
import sys
import time

import jieba
import jieba.analyse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)          # 仓库根目录（weekpath.py 在哪）
import weekpath  # noqa: E402

# jieba 首次导入会构建前缀词典，测速时把这段时间排除在外
jieba.initialize()

TEXT = open(weekpath.data_path("愚公移山.txt"), encoding="utf-8").read()

# 课程领域术语：这些词通用词典里没有，或词频太低切不出来
DOMAIN_WORDS = ["愚公", "智叟", "叩石垦壤", "寒暑易节", "子子孙孙", "无穷无尽", "夸娥氏", "箕畚"]


def segment(text, extra=None, freq=200000):
    """用给定词典分词；extra 里的词按指定词频加入。"""
    if extra:
        for w in extra:
            jieba.add_word(w, freq=freq)
    return list(jieba.cut(text))


def main():
    print("jieba 版本：", jieba.__version__)

    # 对比句要在「没加任何自定义词」时先算一遍，否则后面的 add_word 会污染基线
    probe = "遂率子孙荷担者三夫，叩石垦壤，箕畚运于渤海之尾。寒暑易节，始一反焉。帝感其诚，命夸娥氏二子负二山。"
    probe_default = "/".join(jieba.cut(probe))

    t0 = time.time()
    base = segment(TEXT)
    t1 = time.time()
    print("默认分词：%d 个词块，耗时 %.2f 秒" % (len(base), t1 - t0))

    t0 = time.time()
    improved = segment(TEXT, DOMAIN_WORDS)
    t1 = time.time()
    print("加领域词后：%d 个词块，耗时 %.2f 秒" % (len(improved), t1 - t0))

    print("\n【对比句】", probe)
    print("  默认  ：", probe_default)
    print("  加词后：", "/".join(jieba.cut(probe)))

    print("\nTF-IDF 关键词 Top8：", jieba.analyse.extract_tags(TEXT, topK=8))


if __name__ == "__main__":
    main()
