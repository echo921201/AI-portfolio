# 华文小助手 v2.0（Capstone）· 部署目录说明

> 顶层 [`README.md`](../README.md) 是交付版 README（安装 / 启动 / 已知限制 + 六件交付物）；本文件只记这个目录的细节。

## 启动

```powershell
cd week15_部署
streamlit run app.py            # → http://localhost:8501
# 端口占用：streamlit run app.py --server.port 8502
```

## 五个标签页

| 标签 | 做什么 | 用的是 |
|---|---|---|
| 作文批改（主线） | 贴学生作文 → 优点 / 问题 / 修改建议 + 情绪标签 + SVG 表情 | W12 提示词 + W13 SVG + W6 LLM |
| 备课 Agent | 输入课文名 → 4 步备课，带 RAG 与注入防护 | W11 planner + W7 RAG |
| 看图出题 | `data/pic1.jpg` 或上传图片 → 看图写话题 + 评分要点 | W14 多模态（`qwen3-vl-plus`） |
| 语音转写 | 上传/默认音频 → 转写 + 口语点评 | W14（`qwen-audio-3.0-asr-flash` + `qwen-plus`） |
| HSK 查词 | 查生词等级 / 文本超纲词 | W9 工具（`hsk_level` / `text_level`） |

## 实现要点（接入时踩到的真实问题）

- `planner_agent(..., review_plan=False)`：网页里不能 `input()`，否则会卡死。
- `sys.path` 补了 `week11_智能体/课堂作业`、`week14_多模态/课堂作业`、`week09_工具调用/课后作业`（`weekpath` 只登记 `week*` 一级目录）。
- 云端通道：`llm.py` 的 APIEngine 改为优先用百炼（DeepSeek 密钥失效 401 后改；模型由 `CLOUD_MODEL` 指定，演示用 `qwen-plus`）。
- 作文批改：`temperature=0.2`，并在提示词里给出情绪标签的**判定优先级**（≥2 处语法/搭配错误 → 纠错；需解释语言点 → 讲解；只是小改进建议 → 鼓励）——否则同一段作文的标签会不稳定。

## 已知限制

- 知识库只有 `data/` 的等级标准节选与《愚公移山》；问库外内容应回「资料中未提及」。
- 本地 0.5b 模型不稳定（数字类问题易错、响应慢），演示建议云端。
- 语音只做转写 + 点评，未接实时打断（演示页 `week14_多模态/课堂作业/语音三段链路演示.html` 展示的是取消语义）。
- 真实学生作文/录音/照片不上传第三方 API。

## AI 使用披露

- 代码：`app.py` 在 AI 助手协助下编写，本人逐项运行验证并据此调整（含 `review_plan`、`sys.path`、温度与提示词优先级）。
- 文档：由 AI 起草，本人核对后提交。
- 数据：示例作文为自编，不含真实学生数据。
