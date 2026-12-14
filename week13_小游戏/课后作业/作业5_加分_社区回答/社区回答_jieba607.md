# 加分作业（C4 雏形）：社区回答 · jieba issue #607

> 目标问题：**fxsjy/jieba #607 "bug? add_word失败了"**
> 状态：2018-03-19 创建，**至今 open、0 条评论**
> 链接：https://github.com/fxsjy/jieba/issues/607

## 一、为什么挑这条

- 讲义的 C4 雏形是「在社区回答一个他人的问题」
- 这条 issue 挂了 **8 年没人回**，而且是**真问题**（不是用户误用）
- 我刚好在 W13 的开源改造里碰过同一类问题（`add_word` 不生效），能给出**实测过的答案**

## 二、我的诊断（本地实测，jieba 0.42.1）

复现提问者的代码：

```python
import jieba
w = "<song>丑女七回头</song>"
print(jieba.lcut(w))          # ['<', 'song', '>', '丑女', '七', '回头', '<', '/', 'song', '>']
jieba.add_word(w, freq=100000)
print(jieba.lcut(w))          # 一模一样，没变
print(w in jieba.dt.FREQ)     # True ← 词其实加进去了
```

**关键发现**：词确实进了词典（`FREQ` 里能查到），但**切分时根本不会去查它**。

原因在于 jieba 的分块正则：

```python
jieba.re_han_default.pattern
# ([一-鿕a-zA-Z0-9+#&\._%\-]+)
```

这个字符集**不包含 `<`、`>`、`/`**。jieba 先把句子按这个正则切成"汉字块"，只对块内内容做词典匹配——所以含这些符号的整词永远匹配不上。

验证：把这三个符号加进正则后，整块就出来了：

```python
import re, jieba
jieba.re_han_default = re.compile('([\u4E00-\u9FD5a-zA-Z0-9+#&\._%\-<>/]+)')
print(jieba.lcut("<song>丑女七回头</song>"))
# ['<song>丑女七回头</song>']
```

## 三、准备发布的回答（中文）

```markdown
这个问题不是 `add_word` 失败，而是**分块正则把带标点的词挡在词典匹配之外**了。

在 jieba 0.42.1 上复现你的例子：

```python
import jieba
w = "<song>丑女七回头</song>"
jieba.add_word(w, freq=100000)
print(w in jieba.dt.FREQ)   # True —— 词确实进词典了
print(jieba.lcut(w))        # 仍然被切开
```

词进了词典却匹配不到，原因是 jieba 在查词典前会先用 `re_han_default` 把句子切成"汉字块"：

```python
jieba.re_han_default.pattern
# ([一-鿕a-zA-Z0-9+#&\._%\-]+)
```

这个字符集里没有 `<`、`>`、`/`，所以 `<song>丑女七回头</song>` 会被拆成
`<` / `song` / ... 几个块，词典匹配只发生在块**内部**，整词自然永远匹配不上。

如果确实要保留带尖括号的整词，可以放宽这个正则（注意副作用：所有含 `<` `>` `/`
的文本都会被当成一个块，标点不再独立成词）：

```python
import re, jieba
jieba.re_han_default = re.compile('([\u4E00-\u9FD5a-zA-Z0-9+#&\._%\-<>/]+)')
print(jieba.lcut("<song>丑女七回头</song>"))
# ['<song>丑女七回头</song>']
```

更稳的做法一般是在分词**之后**做合并/还原（把标签当结构处理，而不是当词），
因为把标点并进块会影响其它正常文本的切分。
```
```

## 四、已发布 ✅

| 项 | 内容 |
|---|---|
| 发布位置 | https://github.com/fxsjy/jieba/issues/607 |
| 评论链接 | https://github.com/fxsjy/jieba/issues/607#issuecomment-7689002057 |
| 评论 ID | 7689002057 |
| 发布账号 | echo921201 |
| 发布时间 | 2026-12-14 13:47（UTC 05:47） |

已通过 GitHub API 核验：该 issue 的评论数从 **0 变为 1**，内容与上面第三节一致。

## 五、记录（已填）

- **社区**：fxsjy/jieba（GitHub 上 2 万多 star 的中文分词库）
- **问题**：#607 "bug? add_word失败了"，2018-03-19 创建，**此前 0 条回复**
- **我的回答**：https://github.com/fxsjy/jieba/issues/607#issuecomment-7689002057
- **回答要点**：`add_word` 确实写入了 `FREQ`，但与 `re_han_default` 的分块正则冲突（字符集不含 `<` `>` `/`）；给出放宽正则的验证代码与副作用说明
