# W7 RAG 学科知识库问答器
# 依赖：pip install langchain langchain-community langchain-chroma langchain-ollama chromadb
# 准备：ollama pull nomic-embed-text
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import weekpath  # noqa: E402  数据路径 + 加载 .env

weekpath.load_env()

from langchain_community.document_loaders import TextLoader  # noqa: E402
from langchain_text_splitters import RecursiveCharacterTextSplitter  # noqa: E402
from langchain_ollama import OllamaEmbeddings  # noqa: E402
from langchain_chroma import Chroma  # noqa: E402

# 知识库语料 = data/ 下全部 .txt（等级标准节选 + 愚公移山课文）。
# W11 注入实验的毒行要加在「备课课文」data/愚公移山.txt 末尾——
# 检索按语义相似度取 top-k，毒行必须落在被检索课文里才会进入上下文。
CORPUS_GLOB = weekpath.data_path("*.txt")
PERSIST = weekpath.root_path("chroma_db")            # .gitignore 已排除

_retriever = None


def _clear_store():
    """清空向量库全部 collection（rebuild 前调用，防止新旧 chunk 累积）。"""
    import chromadb
    client = chromadb.PersistentClient(path=PERSIST)
    for col in client.list_collections():
        client.delete_collection(col.name)


def _corpus_signature():
    """语料指纹：全部 txt 的（文件名, 大小, 修改时间）。
    任何一个文件被改过（如 W11 注入实验下毒/消毒），指纹就变。"""
    return tuple((os.path.basename(f), os.path.getsize(f), os.path.getmtime(f))
                 for f in sorted(glob.glob(CORPUS_GLOB)))


def get_retriever(k=4, rebuild=False):
    """延迟构建：import 本模块不会触发 embedding 计算，
    只有真正检索时才建库；已存在 chroma_db 且语料没改过则直接复用。
    语料变了（大小/mtime 任一变化）自动清旧库重建——W11 注入实验
    改完 txt 直接重跑 planner 即可生效，不需要手动删库。
    rebuild=True 强制重建。k 默认 4：语料合并后 top-3 可能挤掉末尾新增段。"""
    global _retriever
    sig = _corpus_signature()
    stamp = os.path.join(PERSIST, "corpus.stamp")
    old_sig = None
    if os.path.exists(stamp):
        try:
            old_sig = open(stamp, encoding="utf-8").read()
        except OSError:
            pass
    changed = (old_sig != repr(sig))
    if _retriever is not None and not rebuild and not changed:
        return _retriever
    emb = OllamaEmbeddings(model="nomic-embed-text")   # 本地嵌入，数据不出本机
    if (not rebuild and not changed
            and os.path.exists(PERSIST) and os.listdir(PERSIST)):
        vs = Chroma(persist_directory=PERSIST, embedding_function=emb)
    else:
        if os.path.exists(PERSIST):
            _clear_store()
        docs = []
        for f in sorted(glob.glob(CORPUS_GLOB)):
            docs += TextLoader(f, encoding="utf-8").load()
        splits = RecursiveCharacterTextSplitter(
            chunk_size=500, chunk_overlap=50).split_documents(docs)
        vs = Chroma.from_documents(splits, emb, persist_directory=PERSIST)
        with open(stamp, "w", encoding="utf-8") as fh:
            fh.write(repr(sig))
    _retriever = vs.as_retriever(search_kwargs={"k": k})
    return _retriever


def retrieve(question):
    return "\n".join(d.page_content for d in get_retriever().invoke(question))


def build_prompt(question, ctx):
    return ("根据以下资料回答问题，资料中没有的内容就如实说“资料中未提及”：\n"
            "%s\n\n问题：%s" % (ctx, question))


if __name__ == "__main__":
    from llm import LLM          # week06 的模块，靠 weekpath 才能 import 到

    llm = LLM()
    q = " ".join(sys.argv[1:]) or "HSK4 要求掌握哪些语法点？"
    ctx = retrieve(q)
    print("【检索片段】\n", ctx[:300], "\n---")
    # 隐私任务用 prefer="local"；复杂任务用 prefer="api"
    print(llm.ask(build_prompt(q, ctx), prefer="local"))
