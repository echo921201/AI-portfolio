# W14 多模态接入：图像理解 + 语音转写
# 依赖：pip install openai python-dotenv（复用 W4）
#
# 密钥按预习单第 1 步配：变量名 QWEN_API_KEY（旧的 DASHSCOPE_API_KEY 作为回退保留）。
# 平台与套餐自选——教师机用千问 Token Plan（sk-sp- 开头），改用别的平台时
# 只需改 QWEN_BASE_URL 与模型名，下面都从环境变量读。
import os
import sys
import base64

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import weekpath  # noqa: E402  数据路径 + 加载 .env

weekpath.load_env()

import openai  # noqa: E402

_vl = None
_asr = None

# 平台地址与模型名都可改（预习单：变量名与 base_url 都是可改的两处）
QWEN_BASE_URL = os.getenv("QWEN_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
VL_MODEL = os.getenv("VL_MODEL", "qwen-vl-plus")          # 教师机示例：qwen4-max
ASR_MODEL = os.getenv("ASR_MODEL", "qwen-audio-3.0-asr-flash")


def qwen_key():
    """一把密钥尽量覆盖多条链路：先读 QWEN_API_KEY，旧的 DASHSCOPE_API_KEY 作回退。"""
    return os.getenv("QWEN_API_KEY") or os.getenv("DASHSCOPE_API_KEY")


def vl_client():
    """通义视觉模型（兼容 OpenAI 接口）——按需创建，缺密钥时给出可操作的报错。"""
    global _vl
    if _vl is None:
        key = qwen_key()
        if not key:
            raise RuntimeError("未配置 QWEN_API_KEY，图像功能不可用（语音功能不受影响）")
        _vl = openai.OpenAI(base_url=QWEN_BASE_URL, api_key=key)
    return _vl


def asr_client():
    """语音转写客户端——按需创建。

    千问的 ASR 走 OpenAI 兼容接口，同一把 QWEN_API_KEY 就能用；
    没有千问密钥时才回退到 OpenAI 的 whisper-1（需 OPENAI_API_KEY，国内不可直连）。
    """
    global _asr
    if _asr is None:
        key = qwen_key()
        if key:
            _asr = openai.OpenAI(base_url=QWEN_BASE_URL, api_key=key)
        else:
            key = os.getenv("OPENAI_API_KEY")
            if not key:
                raise RuntimeError("未配置 QWEN_API_KEY，语音转写不可用（图像功能不受影响）")
            _asr = openai.OpenAI(api_key=key)
    return _asr


def image_to_exercise(image_path):
    """看图生成'看图写话'练习题。"""
    with open(image_path, "rb") as f:
        img = base64.b64encode(f.read()).decode()
    r = vl_client().chat.completions.create(
        model=VL_MODEL,
        messages=[{"role": "user", "content": [
            {"type": "text", "text": "基于这张图出一道国际中文'看图写话'练习题，并附 3 条评分要点。"},
            {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,%s" % img}},
        ]}],
    )
    return r.choices[0].message.content


def speech_to_text(audio_path):
    """语音转写教学音频。

    千问 ASR 走 DashScope 协议（不是 OpenAI 的 /audio/transcriptions）：
      POST {base}/api/v1/services/aigc/multimodal-generation/generation
      body: {model, input.messages[{type: input_audio, input_audio:{data: "data:audio/wav;base64,..."}}],
             parameters:{format: "wav"|"mp3", sample_rate: "16000"}}
    """
    import requests

    base = QWEN_BASE_URL.replace("/compatible-mode/v1", "").rstrip("/")
    url = base + "/api/v1/services/aigc/multimodal-generation/generation"
    key = qwen_key()
    if not key:
        raise RuntimeError("未配置 QWEN_API_KEY，语音转写不可用（图像功能不受影响）")

    ext = os.path.splitext(audio_path)[1].lower().lstrip(".")
    fmt = ext if ext in ("wav", "mp3", "opus", "m4a") else "wav"
    mime = {"wav": "audio/wav", "mp3": "audio/mpeg", "opus": "audio/opus", "m4a": "audio/mp4"}.get(fmt, "audio/wav")
    with open(audio_path, "rb") as f:
        data_uri = "data:%s;base64,%s" % (mime, base64.b64encode(f.read()).decode())

    body = {
        "model": ASR_MODEL,
        "input": {"messages": [{"role": "user", "content": [
            {"type": "input_audio", "input_audio": {"data": data_uri}}]}]},
        "parameters": {"format": fmt, "sample_rate": "16000"},
    }
    headers = {"Authorization": "Bearer " + key, "Content-Type": "application/json",
               "X-DashScope-SSE": "disable"}
    r = requests.post(url, headers=headers, json=body, timeout=180)
    if r.status_code != 200:
        raise RuntimeError("ASR 调用失败 HTTP %d: %s" % (r.status_code, r.text[:300]))
    j = r.json()
    out = j.get("output", j)
    return out.get("text") or (out.get("sentence") or {}).get("text", "")


def oral_comment(text):
    """口语点评：用百炼文本模型（qwen3.8-flash）；失败再退回 W6 的 LLM()（本地/DeepSeek）。"""
    try:
        model = os.getenv("COMMENT_MODEL", "qwen3.8-flash")
        r = vl_client().chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "请按口语流利度框架点评这段转写文本：\n" + text}],
            timeout=90,
        )
        return r.choices[0].message.content
    except Exception as e:
        print("[百炼点评失败，退回本地 LLM] %s" % str(e)[:80])
        from llm import LLM
        return LLM().ask("请按口语流利度框架点评这段转写文本：\n" + text)


def text_to_speech(text, out_path=None):
    """TTS 朗读（增强线）：qwen3-tts-flash → 下载 wav 到 data/tts_demo.wav。

    DashScope 协议：POST {base}/api/v1/services/aigc/multimodal-generation/generation
    body: {model, input:{text}, parameters:{voice: Cherry}} → output.audio.url
    """
    import requests

    base = QWEN_BASE_URL.replace("/compatible-mode/v1", "").rstrip("/")
    url = base + "/api/v1/services/aigc/multimodal-generation/generation"
    key = qwen_key()
    if not key:
        raise RuntimeError("未配置 QWEN_API_KEY，语音合成不可用")

    model = os.getenv("TTS_MODEL", "qwen3-tts-flash")
    body = {"model": model, "input": {"text": text}, "parameters": {"voice": "Cherry"}}
    r = requests.post(url, headers={"Authorization": "Bearer " + key,
                                    "Content-Type": "application/json"},
                      json=body, timeout=180)
    if r.status_code != 200:
        raise RuntimeError("TTS 调用失败 HTTP %d: %s" % (r.status_code, r.text[:300]))
    audio_url = (r.json().get("output", {}).get("audio", {}) or {}).get("url")
    if not audio_url:
        raise RuntimeError("TTS 未返回 audio.url: %s" % r.text[:200])
    out_path = out_path or weekpath.data_path("tts_demo.wav")
    with open(out_path, "wb") as fh:
        fh.write(requests.get(audio_url, timeout=180).content)
    return out_path


if __name__ == "__main__":
    pic = weekpath.data_path("pic1.jpg")
    audio = weekpath.data_path("student_speech.mp3")
    if not os.path.exists(audio):
        audio = weekpath.data_path("student_speech.wav")   # 备用：wav 也可

    if os.path.exists(pic):
        print("【看图写话】\n", image_to_exercise(pic))
    else:
        print("跳过图像：未找到 data/pic1.jpg（自行放入一张教学图片即可）")

    if os.path.exists(audio):
        text = speech_to_text(audio)
        print("【转写文本】\n", text)
        print("【口语点评】\n", oral_comment(text))
    else:
        print("跳过语音：未找到 data/student_speech.mp3")

# 隐私纪律：放入真实学生作文/录音/照片前必须脱敏并取得授权；
# data/private/ 已在 .gitignore 中排除，绝不提交进公开仓库。
