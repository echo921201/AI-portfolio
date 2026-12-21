# 语音链路单独演示：ASR 转写 + 口语点评（截图留档用）
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))   # 仓库根目录

import weekpath  # noqa: E402

weekpath.load_env()

from multimodal import oral_comment, speech_to_text  # noqa: E402

audio = weekpath.data_path("student_speech.wav")
print("音频：", audio)
text = speech_to_text(audio)
print("\n【转写文本】\n", text)
print("\n【口语点评】\n", oral_comment(text))
