import os
import subprocess
import whisper
from tqdm import tqdm

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
audio_folder = os.path.join(BASE_DIR, "..", "audio")
output_folder = os.path.join(BASE_DIR, "..", "transcriptions")
os.makedirs(output_folder, exist_ok=True)

# 模型加载
model = whisper.load_model("large-v2")

# 分段参数
SEGMENT_LENGTH = 30  # 每段 30 秒，可调整

# 遍历音频文件
audio_files = [f for f in os.listdir(audio_folder) if f.lower().endswith((".mp3", ".wav", ".m4a"))]

for filename in tqdm(audio_files, desc="音频文件处理进度"):
    audio_path = os.path.join(audio_folder, filename)
    print(f"\n正在处理: {filename}")

    # 转为 WAV 单声道 16kHz 临时文件
    temp_wav = os.path.join(output_folder, "temp.wav")
    subprocess.run([
        "ffmpeg", "-y", "-i", audio_path,
        "-ar", "16000", "-ac", "1", temp_wav
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 获取音频总时长
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration", "-of",
         "default=noprint_wrappers=1:nokey=1", temp_wav],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    total_duration = float(result.stdout)

    # 按段转写
    segment_num = 1
    start = 0
    while start < total_duration:
        end = min(start + SEGMENT_LENGTH, total_duration)
        segment_file = os.path.join(output_folder, f"{os.path.splitext(filename)[0]}_part{segment_num}.wav")
        # 提取这一段
        subprocess.run([
            "ffmpeg", "-y", "-i", temp_wav,
            "-ss", str(start), "-to", str(end),
            segment_file
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # 转写
        try:
            result = model.transcribe(segment_file, language=None, task="transcribe")
            text = result["text"]

            # 保存文本
            text_file = os.path.join(output_folder, f"{os.path.splitext(filename)[0]}_part{segment_num}.txt")
            with open(text_file, "w", encoding="utf-8") as f:
                f.write(text)
            print(f"完成段 {segment_num}: {text_file}")
        except Exception as e:
            print(f"转写失败段 {segment_num}, 错误: {e}")

        # 清理段文件
        os.remove(segment_file)

        start += SEGMENT_LENGTH
        segment_num += 1

    # 删除临时 WAV
    os.remove(temp_wav)