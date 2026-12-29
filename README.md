# 华文小助手 v2.0 · Capstone

> 407P1122《人工智能在学习环境中的应用与实践》期末 Capstone
> 学号：F25210206 · 姓名：陈彦妃 · 主线方向：**作文批改**（HSK 3–4）

面向 HSK 3–4 学习者的国际中文教学智能助手：**贴一篇学生作文 → 三段式反馈（优点 / 问题 / 修改建议）+ 情绪标签 + 表情形象**；另含备课 Agent、看图出题、语音转写、HSK 查词工具。

## 六件交付物

| # | 交付物 | 位置 |
|---|---|---|
| ① | Capstone v2.0 源码（tag `v2.0`） | `week15_部署/app.py`（入口）+ 仓库内各周代码 |
| ② | README（安装 / 启动 / 已知限制） | 本文件 |
| ③ | 2 分钟演示视频 | [`演示视频_2分钟.mp4`](演示视频_2分钟.mp4)（2 分 06 秒，真实运行录屏 + 中文旁白）；B 站链接：<https://www.bilibili.com/video/BV1xg2gzuECB/> |
| ④ | 项目报告（约 1000 字，含 AI 使用披露） | [`项目报告.md`](项目报告.md) |
| ⑤ | 路演材料（3 分钟现场 + 2 分钟视频脚本） | [`路演材料_3分钟.md`](路演材料_3分钟.md)、[`演示视频脚本_2分钟.md`](演示视频脚本_2分钟.md) |
| ⑥ | 开源贡献记录（C1–C4） | [`开源贡献记录.md`](开源贡献记录.md) |

> 仓库内同名目录：`f25210206_陈彦妃_CapstoneV2.0/`（内容同顶层交付物）。

## 安装

```powershell
cd week15_部署
python -m pip install streamlit python-dotenv openai requests
# 知识库需要本地 Ollama（W7 RAG 的 embedding）
ollama pull nomic-embed-text
ollama pull qwen2.5:0.5b
```

在仓库根目录放一份 `.env`（**不入仓**，模板见 `.env.example`）：

```
QWEN_API_KEY=sk-...            # 百炼 API Key（云端通道，演示推荐）
QWEN_BASE_URL=https://<workspace>.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
VL_MODEL=qwen3-vl-plus         # 看图出题
ASR_MODEL=qwen-audio-3.0-asr-flash
DEEPSEEK_API_KEY=sk-...        # 可选；W6 原云端通道，失效时仍可回退
```

## 启动

```powershell
cd week15_部署
streamlit run app.py            # → http://localhost:8501
# 端口被占：streamlit run app.py --server.port 8502
```

打开后是 5 个标签页：

| 标签页 | 功能 | 用到的学期技术 |
|---|---|---|
| 作文批改（主线） | 贴作文 → 优点 / 问题 / 修改建议 + 情绪标签 + SVG 表情 | W12 三段式提示词 + W13 情绪形象 + W6 LLM |
| 备课 Agent | 输入课文名 → 4 步备课，带知识库检索与注入防护 | W11 planner_agent + W7 RAG |
| 看图出题 | 用 `data/pic1.jpg` 或上传图片 → 「看图写话」练习题 + 3 条评分要点 | W14 多模态（`qwen3-vl-plus`） |
| 语音转写 | 上传音频 → 转写文本 + 口语流利度点评 | W14 多模态（`qwen-audio-3.0-asr-flash` + 百炼文本模型 `qwen-plus`） |
| HSK 查词 | 查生词等级 / 评估课文超纲词 | W9 工具调用（`hsk_level` / `text_level`） |

## 已知限制

- **知识库覆盖小**：`data/` 只有等级标准节选与《愚公移山》课文，库外问题应回「资料中未提及」。
- **本地 0.5b 模型不稳定**：数字类问题易答错；演示建议用「云端优先」。
- **语音只做到转写 + 点评**：TTS 朗读与打断为演示页（`week14_多模态/课堂作业/语音三段链路演示.html`），未接实时 WebSocket。
- **多模态依赖百炼模型权限**：视觉 / 语音模型需账号已开通；未开通时会给出错误提示，不影响作文批改主线。
- 真实学生作文/录音/照片不上传第三方 API，素材用自编或 AI 生成并标注。

## 运行截图（真实浏览器交互）

用 Playwright 驱动 Chrome 逐页点击后截图（非渲染图、非拼贴），见 `week16_收官/`：

| 文件 | 内容 |
|---|---|
| `P1_壳跑通_首页.png` | 页面打开，5 个标签页 |
| `P1_作文批改_纠错.png` / `P1_作文批改_鼓励.png` | 错误作文 → 纠错 + 红色表情；好作文 → 鼓励 + 绿色表情 |
| `P1_备课Agent输出.png` | 「愚公移山」→ 4 步备课方案 |
| `P1_看图出题.png` | 图像 → 看图写话题 + 评分要点 |
| `P1_语音转写.png` | 音频 → 转写文本 + 口语点评 |
| `P1_HSK查词.png` | 查生词等级 |

> 演示视频 `演示视频_2分钟.mp4` 的画面是真实运行录屏（同一套操作、非截图拼贴），**旁白由 AI 语音合成（qwen3-tts-flash）**，已在 `项目报告.md` 第五节披露。

## 技术整合与可验证痕迹

| 学期技术 | 落点 | 证据 |
|---|---|---|
| W7 RAG 知识库 | `week07_RAG/rag_qa.py`（Chroma + `nomic-embed-text`，随语料变化自动重建） | 备课 Agent 输出引用资料 |
| W9 工具调用 | `week09_工具调用/课后作业/tool_agent_4tools.py` | App「HSK 查词」页、`作业1/2` 文档 |
| W10 MCP | `week10_MCP/课堂作业/hsk_mcp_server.py` + client | 运行截图与 `mcp_practice.md` |
| W11 多步规划 + 注入防护 | `week11_智能体/课堂作业/planner_agent.py` | `注入实验记录.md`（基线与防护前后输出） |
| W12 三段式 + 情绪标签 | `week12_低代码/课堂作业/system_prompt_情绪标签版.md`、Coze 截图 | App 作文批改输出、7 张真实截图 |
| W13 情绪形象（L1） | `week13_小游戏/课堂作业/`（SVG + 降级） | `改动说明与迭代记录.md`、两张真实截图 |
| W14 多模态 | `week14_多模态/课堂作业/multimodal.py` | `运行输出_W14.txt`、三张截图 |
| W15 部署 | `week15_部署/app.py` | `streamlit run` 启动截图 |

## 开源贡献与项目

- jieba 改造（3 处，含许可证核查表）：`week13_小游戏/课后作业/作业4_开源项目/`
- 社区回答：jieba issue #607 → https://github.com/fxsjy/jieba/issues/607#issuecomment-7689002057
- 汇总：`开源贡献记录.md`

## 隐私与密钥

- `.env` 不入仓（`.gitignore` 已排除），提交前运行：`git status`、`git log --all -- .env` 均无命中。
- 图片素材 `data/pic1.jpg` 为 **AI 生成并标注**；音频 `data/student_speech.wav` 为自编朗读的 TTS 合成（非真实学生）。
- 真实学生素材需脱敏并取得授权后才可使用，`data/private/` 已排除。

## AI 使用披露（摘）

本项目代码、文档与排错均在 AI 助手协助下完成；本人对每一步运行结果逐项复核、确认取舍并对最终提交负责。详见 `项目报告.md` 第五节。
