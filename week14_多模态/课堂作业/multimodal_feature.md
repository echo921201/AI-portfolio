# 实验：多模态接入记录（multimodal_feature.md）

> W14 当堂交付：**图像 1 次 + 语音 1 次接入记录**，含学科用途与合规说明。
> 两条链路都实测跑通了，运行输出见 `运行输出_W14.txt`。

## 一、最终结果（2026-12-21 实测）

| 链路 | 模型 | 接口 | 结果 |
|---|---|---|---|
| **图像理解** | `qwen3-vl-plus` | OpenAI 兼容 `chat.completions`（base64 + image_url） | ✅ 输出「看图写话」练习题 + 3 条评分要点 |
| **语音转写** | `qwen-audio-3.0-asr-flash` | DashScope 协议 `.../api/v1/services/aigc/multimodal-generation/generation` | ✅ 音频 → 转写文本 |
| **口语点评** | `qwen3.8-flash`（文本） | OpenAI 兼容 | ✅ 按口语流利度框架给出点评 |
| **语音合成（增强线）** | `qwen3-tts-flash` | DashScope 协议（同 ASR 端点） | ✅ 文本 → 音频，可听可停（见 `语音三段链路演示.html`） |
| **打断（增强线）** | —（前端演示） | 停播 + 丢弃旧回复 + 状态回 listening | ✅ 演示页日志记录响应耗时 |

**全流程跑法**（在 `week14_多模态/课堂作业/` 下）：

```powershell
python multimodal.py       # 图像 + ASR + 点评
python asr_only.py         # 只跑语音链路（截图用）
```

输出顺序：`【看图写话】` → `【转写文本】` → `【口语点评】`，完整原文见 `运行输出_W14.txt`。

**截图留档**：

| 截图 | 内容 |
|---|---|
| `截图_ASR转写.png` | 真实 cmd 窗口：音频 → 转写文本 |
| `截图_ASR点评.png` | 真实 cmd 窗口：流利度点评输出 |
| `截图_语音三段链路演示.png` | 浏览器打开演示页：TTS 朗读 → 打断（状态 listening，日志记录耗时） |

## 二、图像链路：接了什么

**代码位置**：`multimodal.py` → `image_to_exercise()`
**素材**：`data/pic1.jpg`（AI 生成并标注；`make_pic.py` 可复现）
**调用形态**：图片 → base64 → `content` 数组（`text` + `image_url` data URI）→ 多模态模型

```python
r = vl_client().chat.completions.create(
    model=VL_MODEL,                 # .env 里设 qwen3-vl-plus
    messages=[{"role": "user", "content": [
        {"type": "text", "text": "基于这张图出一道国际中文'看图写话'练习题，并附 3 条评分要点。"},
        {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,%s" % img}},
    ]}],
)
```

**实际输出（节选）**：题目要求「用中文写一段话（50–100字），描述图中的人物、动物、景物……」+ 3 条评分要点
（内容完整性 / 语言准确性 / 逻辑性与想象力），还附了教师参考示例。

## 三、语音链路：接了什么

**代码位置**：`multimodal.py` → `speech_to_text()`

千问 ASR 走的是 **DashScope 协议**，不是 OpenAI 的 `/audio/transcriptions`（试过，返回 404）：

```
POST {base}/api/v1/services/aigc/multimodal-generation/generation
Authorization: Bearer <QWEN_API_KEY>
X-DashScope-SSE: disable
{
  "model": "qwen-audio-3.0-asr-flash",
  "input": {"messages": [{"role": "user", "content": [
      {"type": "input_audio", "input_audio": {"data": "data:audio/wav;base64,..."}}]}]},
  "parameters": {"format": "wav", "sample_rate": "16000"}
}
```

**实际输出**：

```
【转写文本】 大家好，我叫小明。昨天我去了公园，公园里有花、有树，还有很多小朋友。我觉得今天很开心。
```

**口语点评**：随后接一步文本模型，按流利度框架点评（流畅性 / 连贯性 / 词汇句式 / 话题展开 / 语用自然度 / 逻辑指代），
指出了「昨天去公园」和「今天很开心」的时间逻辑不一致等真实问题。

> 素材说明：`data/student_speech.wav` 目前是 **Windows TTS（Huihui 语音）合成的自编朗读**，用来验证链路；
> 讲义要求的是**本人手机录 20–30 秒**，录好后放到 `data/student_speech.mp3` 即可覆盖（脚本会优先用 mp3）。
> 无论哪一种都**不是真实学生录音**，不涉及学生隐私。

## 四、调试过程（两次踩坑，值得记）

1. **OpenAI 兼容 `audio.transcriptions` 返回 404**：千问 ASR 不兼容这个路径，要换成 DashScope 协议端点。
2. **403 `AccessDenied.Unpurchased`**：账号一开始没开通视觉/语音模型（只开通了 `qwen-turbo`）。
   换公共端点、换 Key 权限都无效；后来账号侧模型开通后，`qwen3-vl-plus`、`qwen3.8-flash` 等即可调用。
   此时 `qwen-vl-plus` 反而已下线（404），所以 `.env` 里用了 `VL_MODEL=qwen3-vl-plus`。
3. 本地 Ollama（`qwen2.5:0.5b`）做点评时超时，DeepSeek 密钥失效（401），因此点评改用百炼 `qwen3.8-flash`。
4. **TTS 模型名**：讲义示例是 `qwen-audio-3.0-tts-plus`，但当前账号的模型列表里没有它；实测可用的合成模型是 **`qwen3-tts-flash`**（返回 `output.audio.url`，下载即可）。

## 五、学科用途（为什么值得接）

| 能力 | 学科场景 | 教学价值 |
|---|---|---|
| 图像理解 | 看图写话出题、汉字笔顺纠错、课文插图问答 | 把「命题」自动化；学生看图写话后接 W12 的三段式批改闭环 |
| 语音转写 | 口语练习转写 + 流利度点评、发音偏误记录 | 把口语练习变成可用文本，接「转写 → 点评 → 反馈」链路 |

**与 Capstone 的关系**：v2.0 已跑通图像与语音链路，可作为演示的第二页/加分能力（见 `week15_部署/`）。

## 六、合规与隐私

| 项 | 处理 |
|---|---|
| 图片素材 | **AI 生成**（`make_pic.py`，已标注）；无真人影像、无第三方素材 |
| 音频素材 | 自编内容；当前为 TTS 合成，**待替换为本人录音**；不使用真实学生录音 |
| 真实学生数据 | 真实作文/录音/照片**不传第三方 API**，必须脱敏并取得授权；`data/private/` 已在 `.gitignore` |
| 密钥 | 只在 `.env`，不入仓（提交前已跑 `git status` 与 `git log --all -- .env`） |
