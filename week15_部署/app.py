# Capstone v2.0 · 华文小助手（国际中文教学智能助手）
# 运行（在本目录下）：streamlit run app.py    ->  http://localhost:8501
# 依赖：pip install streamlit python-dotenv openai requests
#
# 主线：作文批改（W12 三段式 + W13 情绪形象）
# 其他能力：W7 RAG 知识库 / W11 多步备课 Agent / W14 多模态（看图出题 + 语音转写）/ W9 工具查等级
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                    # 仓库根目录（weekpath.py 在哪）
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "week11_智能体", "课堂作业"))     # planner_agent
sys.path.insert(0, os.path.join(ROOT, "week14_多模态", "课堂作业"))     # multimodal
sys.path.insert(0, os.path.join(ROOT, "week09_工具调用", "课后作业"))   # hsk_level / text_level

import weekpath  # noqa: E402

weekpath.load_env()

import streamlit as st  # noqa: E402

st.set_page_config(page_title="华文小助手 v2.0", page_icon="\U0001F4DA", layout="centered")
st.title("华文小助手 v2.0")
st.caption("国际中文教学智能助手 · 主线：HSK 作文批改 · 情绪形象 · 备课 Agent · 看图出题 · 语音转写")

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

GOOD = ("我叫小明，今年十八岁。我在中国学习汉语。我喜欢吃中国菜，也喜欢看书。"
        "我的学校很大，有很多树。我每天早上七点起床，八点上课。下午我和朋友一起打球。"
        "我觉得学习汉语很有意思。")


def load_prompt():
    return open(PROMPT_PATH, encoding="utf-8").read()


def ask_llm(text, prefer):
    from llm import LLM
    # 低温度：批改与情绪标签更稳定（演示可复现）
    return LLM().ask(text, prefer=prefer, temperature=0.2)


def parse_emotion(out):
    m = re.findall(r"情绪[：:]\s*(鼓励|讲解|纠错)", out or "")
    return m[-1] if m else "讲解"


def engine_radio(key):
    """云端 = 百炼（默认 qwen-flash，可在 .env 用 CLOUD_MODEL 改）；本地 = Ollama。默认云端，演示更稳。"""
    cloud_model = os.getenv("CLOUD_MODEL", "qwen3.8-flash")
    return st.radio("引擎", ["云端优先（百炼 %s）" % cloud_model, "本地优先（Ollama）"],
                    index=0, horizontal=True, key=key)


def prefer_of(engine):
    return "api" if engine.startswith("云端") else "local"


tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["作文批改", "备课 Agent", "看图出题", "语音转写", "HSK 查词"])

# ---------------------------------------------------------------- 1 作文批改
with tab1:
    st.markdown("##### 贴一段学生作文 → 「优点 / 问题 / 修改建议」三段反馈 + 情绪标签 + 表情")
    essay = st.text_area("学生作文", value=SAMPLE, height=170)
    c1, c2 = st.columns([3, 2])
    with c1:
        engine = engine_radio("engine_essay")
    with c2:
        st.caption("云端 = 百炼；本地 = Ollama（需先 ollama pull）")
    if st.button("批改", type="primary"):
        prefer = prefer_of(engine)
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
                st.info("常见原因：云端密钥未配置 / 本地 Ollama 未启动 / 模型名不可用。")

# ---------------------------------------------------------------- 2 备课 Agent
with tab2:
    st.markdown("##### 多步备课 Agent（W11 Plan-then-Execute + W7 RAG，带提示注入防护）")
    lesson = st.text_input("课文名称", "愚公移山")
    engine2 = engine_radio("engine_plan")
    if st.button("生成备课方案", key="plan"):
        prefer = prefer_of(engine2)
        with st.spinner("检索知识库并规划、执行 4 步…"):
            try:
                from planner_agent import planner_agent
                out = planner_agent(lesson, auto_confirm=True, prefer=prefer, review_plan=False)
                st.markdown(out)
            except Exception as e:
                st.error("运行失败：%s" % e)
                st.info("常见原因：云端密钥未配置 / 本地 Ollama 未启动 / 未拉取 nomic-embed-text。")

# ---------------------------------------------------------------- 3 看图出题
with tab3:
    st.markdown("##### 多模态：给一张教学图片 → 生成「看图写话」练习题 + 3 条评分要点")
    pic = weekpath.data_path("pic1.jpg")
    if os.path.exists(pic):
        st.image(pic, caption="示例素材：data/pic1.jpg（AI 生成，已标注）", width=360)
    uploaded = st.file_uploader("或上传一张图片（jpg/png）", type=["jpg", "jpeg", "png"])
    if st.button("生成看图写话题", key="img"):
        with st.spinner("视觉模型识图中…"):
            try:
                from multimodal import image_to_exercise
                path = pic
                if uploaded is not None:
                    path = os.path.join(ROOT, "data", "_upload_tmp.jpg")
                    with open(path, "wb") as fh:
                        fh.write(uploaded.getvalue())
                st.markdown(image_to_exercise(path))
            except Exception as e:
                st.error("出题失败：%s" % e)
                st.info("常见原因：QWEN_API_KEY / QWEN_BASE_URL 未配置，或视觉模型不可用。")

# ---------------------------------------------------------------- 4 语音转写
with tab4:
    st.markdown("##### 多模态：上传一段音频 → 转写文本 + 口语流利度点评")
    st.caption("示例音频：`data/student_speech.wav`（TTS 合成自编朗读，已标注）；真实学生录音必须先脱敏。")
    audio_file = st.file_uploader("上传音频（wav/mp3）", type=["wav", "mp3"])
    default_audio = weekpath.data_path("student_speech.wav")
    if st.button("转写并点评", key="asr"):
        with st.spinner("转写 + 点评中…"):
            try:
                from multimodal import oral_comment, speech_to_text
                path = default_audio
                if audio_file is not None:
                    ext = os.path.splitext(audio_file.name)[1] or ".wav"
                    path = os.path.join(ROOT, "data", "_upload_tmp" + ext)
                    with open(path, "wb") as fh:
                        fh.write(audio_file.getvalue())
                text = speech_to_text(path)
                st.markdown("**转写文本**")
                st.write(text)
                st.markdown("**口语点评**")
                st.markdown(oral_comment(text))
            except Exception as e:
                st.error("转写失败：%s" % e)
                st.info("常见原因：QWEN_API_KEY 未配置 / 音频格式不支持 / 模型不可用。")

# ---------------------------------------------------------------- 5 HSK 查词
with tab5:
    st.markdown("##### 工具调用（W9）：查生词 HSK 等级 / 评估一段文本的超纲词")
    word = st.text_input("查一个词", "把")
    if st.button("查等级", key="tool_word"):
        try:
            from tool_agent_4tools import hsk_level
            st.success(hsk_level(word))
        except Exception as e:
            st.error("查询失败：%s" % e)
    st.markdown("---")
    passage = st.text_input("一段课文（查超纲词）", "我们把书看完了，然后一起去公园。")
    if st.button("评估文本", key="tool_text"):
        try:
            from tool_agent_4tools import text_level
            st.info(text_level(passage, target="4"))
        except Exception as e:
            st.error("评估失败：%s" % e)

with st.sidebar:
    st.markdown("### 产品定位")
    st.markdown("面向 HSK 3–4 中文学习者的作文批改助手：\n"
                "三段式反馈 + 情绪标签 + 表情驱动。")
    st.markdown("### 整合的学期技术")
    st.markdown("- W7 RAG 知识库（Chroma + 本地 embedding）\n"
                "- W9 工具调用（hsk_level / text_level）\n"
                "- W11 多步规划（Plan-then-Execute + 注入防护）\n"
                "- W12 三段式提示词 + 情绪标签\n"
                "- W13 情绪形象（SVG 表情）\n"
                "- W14 多模态（看图出题 / 语音转写）")
    st.markdown("### 已知限制")
    st.markdown("- 知识库只覆盖课程节选与《愚公移山》\n"
                "- 本地 0.5B 模型对资料利用不稳，演示建议云端\n"
                "- 语音只做转写 + 点评，未接实时打断\n"
                "- 真实学生数据不上传第三方 API")
