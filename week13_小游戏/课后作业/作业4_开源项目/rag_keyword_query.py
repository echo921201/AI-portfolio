# 开源项目改造 · 改动 2：把 jieba 关键词抽取接进 W7 的 RAG 检索
#
# 做法：同一个问题，先整句检索，再用 jieba 抽关键词后检索，对比 top 片段。
# 运行：python rag_keyword_query.py   （在作业4_开源项目目录下）
import os
import sys

import jieba
import jieba.analyse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)          # 仓库根目录（weekpath.py 在哪）

import weekpath  # noqa: E402

weekpath.load_env()

from rag_qa import retrieve  # noqa: E402  W7 的知识库检索

DOMAIN_WORDS = ["愚公", "智叟", "叩石垦壤", "寒暑易节", "子子孙孙", "无穷无尽", "夸娥氏", "箕畚"]
for _w in DOMAIN_WORDS:
    jieba.add_word(_w, freq=200000)

QUESTIONS = [
    "把字句的教学难点有哪些",
    "HSK4 词汇量要求是多少",
    "《愚公移山》可以设计什么课堂活动",
]


def keyword_query(q):
    kws = jieba.analyse.extract_tags(q, topK=5)
    return " ".join(kws) if kws else q


def hit(ctx, target):
    return target in ctx


def main():
    for q in QUESTIONS:
        kq = keyword_query(q)
        ctx_raw = retrieve(q)
        ctx_kw = retrieve(kq)
        print("=" * 70)
        print("问题：", q)
        print("关键词：", kq)
        print("整句检索 前 120 字：", ctx_raw[:120].replace("\n", " "))
        print("关键词检索 前 120 字：", ctx_kw[:120].replace("\n", " "))

    # 一个可量化的点：HSK4 词量问题里资料含 3245，看两种检索是否都把它带进来
    q = "HSK4 词汇量要求是多少"
    kq = keyword_query(q)
    print("=" * 70)
    print("[对照] 问题：", q, "| 关键词：", kq)
    print("整句检索含「3245」：", hit(retrieve(q), "3245"))
    print("关键词检索含「3245」：", hit(retrieve(kq), "3245"))


if __name__ == "__main__":
    main()
