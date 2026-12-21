# 华文小助手 v2.0（Capstone）

> 407P1122 期末 Capstone · 把一学期的产出装进一个能演示的壳
> 壳：Streamlit（W15 骨架）；内容：W7 RAG + W11 备课 Agent + W12 三段式批改 + W13 情绪形象

## 一、安装

```powershell
pip install streamlit python-dotenv openai langchain langchain-community langchain-chroma langchain-ollama
```

本地引擎需要：

```powershell
ollama pull qwen2.5:0.5b
ollama pull nomic-embed-text
```

`.env`（仓库根目录，**不入仓**）：

```
DEEPSEEK_API_KEY=sk-...
LOCAL_MODEL=qwen2.5:0.5b
```

## 二、启动

```powershell
cd week15_部署
streamlit run app.py
```

浏览器打开 http://localhost:8501 （端口占用时加 `--server.port 8502`）。

**两个标签页**：

| 标签 | 做什么 | 用的是 |
|---|---|---|
| 作文批改 | 贴学生作文 → 优点 / 问题 / 修改建议 + 情绪标签 + 表情 | W12 提示词 + W13 SVG + W6 LLM |
| 备课 Agent | 输入课文名 → 4 步备课（定要点/目标/教案框架/练习），带注入防护 | W11 planner + W7 RAG |

## 三、已知限制

- **知识库覆盖面小**：只有 `data/` 下的等级标准节选与《愚公移山》课文；问库外内容应回「资料中未提及」。
- **本地 0.5b 模型不稳定**：数字类问题（如 HSK4 词汇量）容易答错，建议切「云端优先」（DeepSeek）。
- **多模态已跑通，但尚未进页面**：看图出题与语音转写见 `week14_多模态/课堂作业/`（W14 实测）；如需演示，可把它作为第二页接进来。
- **计划的审阅在终端里**：`planner_agent` 的 `review_plan` 走 `input()`，网页里关闭（`review_plan=False`），改由按钮触发。
- 本地未启动 Ollama 时，会给出「常见原因」提示而不是崩溃。

## 四、本周做了什么改动（W15 起始）

| 文件 | 改动 |
|---|---|
| `week15_部署/app.py` | 新增：作文批改页（W12 提示词直接读仓库里那份 md）+ 备课 Agent 页（W11 planner） |
| 同上 | `planner_agent(..., review_plan=False)`——网页里不能 `input()`，否则会卡死；这是接入时踩到的真实问题 |
| 同上 | 补 `sys.path` 指向 `week11_智能体/课堂作业`（`weekpath` 只登记到 `week*` 一级目录，二级进不来） |

## 五、AI 使用披露

- 代码：`app.py` 由 AI 起草，我审阅并改了导入路径、`review_plan` 参数；实跑 `streamlit run` 验证能打开（HTTP 200）。
- 文档：本 README 与 `Capstone启动盘点.md` 由 AI 起草，我核对后提交。
- 数据：示例作文为自编，不含真实学生数据。
