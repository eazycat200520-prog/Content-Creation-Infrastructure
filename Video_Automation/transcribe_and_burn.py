"""
تمبلت 4: يطلّع نص الفيديو ويكتبه عليه (سبتايتل عربي).

بيستخدم faster-whisper (تحويل الكلام لنص) و FFmpeg (كتابة النص على الفيديو).
قبل ما تشغّله:
  1. pip install faster-whisper
  2. سطّب خط عربي على الجهاز (مثال: Noto Naskh Arabic). من غيره النص هيطلع مربعات.
  3. حط مسار الفيديو وغيّر الإعدادات اللي تحت.
  4. شغّل:  python transcribe_and_burn.py
"""

# ======================== الإعدادات ========================
VIDEO_PATH = "input.mp4"          # مسار الفيديو الأصلي
LANGUAGE = "ar"                   # لغة الكلام: ar عربي، en إنجليزي
MODEL_SIZE = "small"              # tiny أسرع وأقل دقة، medium أدق وأبطأ
BURN_SUBTITLES = True             # تحط النص على الفيديو نفسه؟
FONT_NAME = "Noto Naskh Arabic"   # اسم الخط العربي المتسطّب على جهازك
FONT_SIZE = 20                    # حجم الخط
OUTPUT_VIDEO = "output_subtitled.mp4"
OUTPUT_SUBTITLES = "output.srt"
# ==========================================================

import os
import shutil
import subprocess
import sys


def format_timestamp(seconds: float) -> str:
    hours, remainder = divmod(max(seconds, 0.0), 3600)
    minutes, secs = divmod(remainder, 60)
    whole = int(secs)
    millis = int(round((secs - whole) * 1000))
    return f"{int(hours):02d}:{int(minutes):02d}:{whole:02d},{millis:03d}"


def transcribe(video_path: str, model_size: str, language: str) -> list:
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("faster-whisper مش متسطّب.")
        print("شغّل الأمر ده الأول:  pip install faster-whisper")
        raise SystemExit(1)

    print(f"بحمّل الموديل {model_size} ... (أول مرة بينزّل شوية ميجا)")
    model = WhisperModel(model_size, device="auto", compute_type="int8")
    print("بسمع الفيديو وأنا بكتب ...")
    segments, _info = model.transcribe(video_path, language=language, vad_filter=True)
    return [(segment.start, segment.end, segment.text.strip()) for segment in segments]


def write_srt(segments: list, srt_path: str) -> None:
    lines = []
    for index, (start, end, text) in enumerate(segments, start=1):
        lines.append(str(index))
        lines.append(f"{format_timestamp(start)} --> {format_timestamp(end)}")
        lines.append(text)
        lines.append("")
    with open(srt_path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))
    print(f"النص اتحفظ في: {srt_path}")


def burn_subtitles(video_path: str, srt_path: str, output_path: str) -> bool:
    """يكتب ملف الترجمة على الفيديو. بيشتغل من مجلد الفيديو عشان المسارات تبقى بسيطة."""
    video_dir = os.path.dirname(os.path.abspath(video_path)) or "."
    video_name = os.path.basename(video_path)
    srt_name = os.path.basename(srt_path)
    output_name = os.path.basename(output_path)

    style = (
        f"FontName={FONT_NAME},FontSize={FONT_SIZE},"
        "PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
        "BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=60"
    )
    command = [
        "ffmpeg", "-y", "-i", video_name,
        "-vf", f"subtitles={srt_name}:force_style='{style}'",
        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
        "-c:a", "copy", "-movflags", "+faststart", output_name,
    ]
    result = subprocess.run(command, cwd=video_dir, capture_output=True, text=True)
    if result.returncode != 0:
        print("FFmpeg وقف. الرسالة:")
        print((result.stderr or "").strip()[-1200:])
        print("لو الرسالة فيها 'No such file' يبقى مسار الفيديو غلط.")
        print("ولو فيها 'fontselect' يبقى اسم الخط مش متسطّب، غيّر FONT_NAME.")
        return False
    print(f"الفيديو النهائي: {os.path.join(video_dir, output_name)}")
    return True


def main() -> int:
    if shutil.which("ffmpeg") is None:
        print("FFmpeg مش موجود. سطّبه الأول (شوف START-HERE.md).")
        return 1
    if not os.path.exists(VIDEO_PATH):
        print(f"مش لاقي الفيديو: {VIDEO_PATH}")
        print("غيّر VIDEO_PATH في الإعدادات لأول الملف.")
        return 1

    segments = transcribe(VIDEO_PATH, MODEL_SIZE, LANGUAGE)
    if not segments:
        print("مفيش كلام اتسمع في الفيديو. اتأكد إن فيه صوت، أو غيّر MODEL_SIZE.")
        return 1

    srt_path = os.path.join(os.path.dirname(os.path.abspath(VIDEO_PATH)), OUTPUT_SUBTITLES)
    write_srt(segments, srt_path)

    if not BURN_SUBTITLES:
        print("خلصت، النص بس زي ما طلبت (BURN_SUBTITLES = False).")
        return 0

    if not burn_subtitles(VIDEO_PATH, srt_path, OUTPUT_VIDEO):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
