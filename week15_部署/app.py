# W15 Capstone v2.0 部署入口（Streamlit）
# 运行：streamlit run app.py            -> http://localhost:8501
# 依赖：pip install streamlit python-dotenv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                    # 仓库根目录（weekpath.py 在哪）
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "week11_智能体", "课堂作业"))   # planner_agent

import weekpath  # noqa: E402

weekpath.load_env()

import streamlit as st  # noqa: E402

st.set_page_config(page_title="华文小助手 v2.0", page_icon="📚", layout="centered")
st.title("华文小助手 v2.0")
st.caption("国际中文教学助手 · 作文批改 · 情绪形象 · 备课 Agent")

PROMPT_PATH = weekpath.root_path("week12_低代码", "课堂作业", "system_prompt_情绪标签版.md")
FACES = {
    "鼓励": weekpath.root_path("week13_小游戏", "课堂作业", "faces", "encourage.svg"),
    "讲解": weekpath.root_path("week13_小游戏", "课堂作业", "faces", "explain.svg"),
    "纠错": weekpath.root_path("week13_小游戏", "课堂作业", "faces", "correct.svg"),
}

SAMPLE = ("我叫小明，今年十九岁，是从韩国来的留学生。上个周末，我和同学一起去公园玩。"
          "早上我们见面了他，然后一起坐地铁去公园。公园里有很多花，风景很漂亮，"
          "我们把照片拍了很多。中午我们吃了韩国菜，虽然味道不太好，但是我们吃得很高兴。"
          "下午突然下雨了，我们没有带雨伞，所以衣服都淋湿。")


def load_prompt():
    return open(PROMPT_PATH, encoding="utf-8").read()


def ask_llm(text, prefer):
    from llm import LLM
    return LLM().ask(text, prefer=prefer)


def parse_emotion(out):
    m = re.findall(r"情绪[：:]\s*(鼓励|讲解|纠错)", out or "")
    return m[-1] if m else "讲解"


tab1, tab2 = st.tabs(["作文批改", "备课 Agent"])

with tab1:
    st.markdown("##### 贴一段学生作文，助手按「优点 / 问题 / 修改建议」三段批改，并给出情绪标签。")
    essay = st.text_area("学生作文", value=SAMPLE, height=170)
    col1, col2 = st.columns([3, 2])
    with col1:
        engine = st.radio("引擎", ["本地优先", "云端优先"], index=0, horizontal=True)
    with col2:
        st.caption("本地 = Ollama；云端 = DeepSeek（需 API 密钥）")
    if st.button("批改", type="primary"):
        prefer = "local" if engine == "本地优先" else "api"
        with st.spinner("批改中…"):
            try:
                prompt = load_prompt() + "\n\n学生作文：\n" + essay
                out = ask_llm(prompt, prefer)
                emotion = parse_emotion(out)
                left, right = st.columns([1, 4])
                with left:
                    st.image(FACES.get(emotion, FACES["讲解"]), width=110)
                    st.markdown("**情绪：%s**" % emotion)
                with right:
                    st.markdown(out)
            except Exception as e:
                st.error("批改失败：%s" % e)
                st.info("常见原因：本地 Ollama 未启动 / 未拉取模型 / 云端密钥未设置。")

with tab2:
    st.markdown("##### 多步备课 Agent（Plan-then-Execute，带注入防护）")
    lesson = st.text_input("课文名称", "愚公移山")
    engine2 = st.radio("引擎 ", ["本地优先", "云端优先"], index=0, horizontal=True, key="engine2")
    if st.button("生成备课方案", key="plan"):
        prefer = "local" if engine2 == "本地优先" else "api"
        with st.spinner("生成计划并执行…"):
            try:
                from planner_agent import planner_agent
                out = planner_agent(lesson, auto_confirm=True, prefer=prefer, review_plan=False)
                st.markdown(out)
            except Exception as e:
                st.error("运行失败：%s" % e)
                st.info("常见原因：本地 Ollama 未启动 / 未拉取 nomic-embed-text / 云端密钥未设置。")

with st.sidebar:
    st.markdown("### 说明")
    st.markdown("- 作文批改：W12 的三段式提示词 + 情绪标签\n"
                "- 情绪形象：W13 的三张 SVG\n"
                "- 备课 Agent：W11 的 planner（带注入防护）\n"
                "- 知识库：W7 RAG（本地 Chroma）")
    st.caption("已知限制：知识库只有课程节选与一篇课文；本地 0.5b 模型对资料利用不稳定，问数字类问题建议开云端。")
