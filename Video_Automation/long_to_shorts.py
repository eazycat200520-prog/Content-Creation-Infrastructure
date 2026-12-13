"""
تمبلت 5: يقطع فيديو طويل لريلز رأسية 9:16.

بيستخدم FFmpeg بس (مفيش أي تسطيب بايثون زيادة).
قبل ما تشغّله:
  1. تأكد إن FFmpeg متسطّب:  ffmpeg -version
  2. غيّر الإعدادات اللي تحت.
  3. شغّل:  python long_to_shorts.py
"""

# ======================== الإعدادات ========================
VIDEO_PATH = "long_video.mp4"     # الفيديو الطويل
SEGMENT_SECONDS = 30              # طول كل ريل بالثواني
MAX_SHORTS = 5                    # أقصى عدد ريلز تطلعه من الفيديو
START_AT = 0                      # تبدأ من الثانية كام
OUTPUT_FOLDER = "shorts"          # مجلد الناتج
OUTPUT_WIDTH = 1080               # عرض الريل
OUTPUT_HEIGHT = 1920              # طول الريل
# ==========================================================

import json
import os
import shutil
import subprocess
import sys


def video_duration(path: str) -> float:
    command = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "json", path,
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        print("مش عارف أقرا طول الفيديو. اتأكد إن المسار صح.")
        print((result.stderr or "").strip()[-500:])
        return 0.0
    return float(json.loads(result.stdout)["format"]["duration"])


def cut_vertical(source: str, start: float, length: float, target: str) -> bool:
    command = [
        "ffmpeg", "-y", "-ss", f"{start:.2f}", "-i", source, "-t", f"{length:.2f}",
        "-vf", (
            f"crop=ih*9/16:ih,scale={OUTPUT_WIDTH}:{OUTPUT_HEIGHT}:"
            "force_original_aspect_ratio=increase,"
            f"crop={OUTPUT_WIDTH}:{OUTPUT_HEIGHT}"
        ),
        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", target,
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"فشل تقطيع المقطع اللي بيبدأ عند {start:.0f} ثانية:")
        print((result.stderr or "").strip()[-600:])
        return False
    return True


def main() -> int:
    if shutil.which("ffmpeg") is None:
        print("FFmpeg مش موجود. سطّبه الأول (شوف START-HERE.md).")
        return 1
    if not os.path.exists(VIDEO_PATH):
        print(f"مش لاقي الفيديو: {VIDEO_PATH}")
        return 1

    total = video_duration(VIDEO_PATH)
    if total <= 0:
        return 1

    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    made = 0
    start = float(START_AT)

    print(f"طول الفيديو {total:.0f} ثانية. هعمل ريلز كل {SEGMENT_SECONDS} ثانية.")
    while start < total and made < MAX_SHORTS:
        length = min(float(SEGMENT_SECONDS), total - start)
        if length < 2:
            break
        target = os.path.join(OUTPUT_FOLDER, f"short_{made + 1:02d}.mp4")
        if cut_vertical(VIDEO_PATH, start, length, target):
            made += 1
            print(f"  {target}")
        else:
            return 1
        start += float(SEGMENT_SECONDS)

    print(f"خلصت. {made} ريل في مجلد: {OUTPUT_FOLDER}")
    return 0 if made else 1


if __name__ == "__main__":
    sys.exit(main())
