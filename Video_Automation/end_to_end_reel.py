"""
تمبلت 6 (من الأول للآخر): من صور + فويس أوفر + نص، لريل رأسي جاهز للنشر.

بيستخدم FFmpeg بس.
قبل ما تشغّله:
  1. حط صورك في مجلد (بترتيب الأسماء)، وحط الفويس أوفر جنبهم.
  2. غيّر الإعدادات اللي تحت.
  3. شغّل:  python end_to_end_reel.py

لو مفيش فويس أوفر، بيتعمل ريل صامت بطول SECONDS_PER_IMAGE لكل صورة.
ولو مفيش ملف ترجمة، بيتعمل ريل من غير نص.
"""

# ======================== الإعدادات ========================
IMAGES_FOLDER = "reel_images"        # مجلد الصور (أو مقاطع فيديو قصيرة)
VOICEOVER_AUDIO = "voiceover.mp3"    # الفويس أوفر (سيبه فاضي "" لو مفيش)
SUBTITLES_FILE = "output.srt"        # ملف الترجمة (سيبه فاضي "" لو مفيش)
OUTPUT_FILE = "reel_final.mp4"       # اسم الريل الناتج
SECONDS_PER_IMAGE = 3                # لو مفيش فويس أوفر: طول كل صورة
FONT_NAME = "Noto Naskh Arabic"      # الخط العربي
FONT_SIZE = 18                       # حجم خط السبتايتل
OUTPUT_WIDTH = 1080                  # عرض الريل
OUTPUT_HEIGHT = 1920                 # طول الريل
# ==========================================================

import json
import os
import shutil
import subprocess
import sys

MEDIA_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov")


def probe_duration(path: str) -> float:
    command = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "json", path,
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        return 0.0
    try:
        return float(json.loads(result.stdout)["format"]["duration"])
    except (KeyError, ValueError):
        return 0.0


def collect_media(folder: str) -> list:
    if not os.path.isdir(folder):
        return []
    return sorted(
        os.path.join(folder, name)
        for name in os.listdir(folder)
        if name.lower().endswith(MEDIA_EXTENSIONS)
    )


def concat_entry(path: str) -> str:
    """يكتب سطر صورة أو مقطع بالشكل اللي FFmpeg بيفهمه."""
    safe_path = os.path.abspath(path).replace("'", "'\\''")
    return f"file '{safe_path}'"


def write_concat_list(items: list, seconds_each: float, list_path: str) -> None:
    lines = []
    for item in items:
        lines.append(concat_entry(item))
        if item.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            lines.append(f"duration {seconds_each:.3f}")
    # آخر صورة بتتكرر مرة كمان عشان تفضل ظاهرة لآخر لحظة
    lines.append(concat_entry(items[-1]))
    with open(list_path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def build(items: list, seconds_each: float, audio: str, subtitles: str, output: str) -> bool:
    output_dir = os.path.dirname(os.path.abspath(output)) or "."
    output_name = os.path.basename(output)
    list_path = os.path.join(output_dir, "_concat_list.txt")
    write_concat_list(items, seconds_each, list_path)

    filters = [
        f"scale={OUTPUT_WIDTH}:{OUTPUT_HEIGHT}:force_original_aspect_ratio=decrease",
        f"pad={OUTPUT_WIDTH}:{OUTPUT_HEIGHT}:(ow-iw)/2:(oh-ih)/2:color=black",
        "setsar=1",
    ]

    sub_name = None
    if subtitles and os.path.exists(subtitles):
        # بننسخ الترجمة باسم مؤقت جوه مجلد الناتج، عشان FFmpeg يلاقيها من غير مشاكل مسارات
        sub_name = "_subs_tmp.srt"
        with open(subtitles, "r", encoding="utf-8") as source_file:
            with open(os.path.join(output_dir, sub_name), "w", encoding="utf-8") as target_file:
                target_file.write(source_file.read())
        style = (
            f"FontName={FONT_NAME},FontSize={FONT_SIZE},"
            "PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
            "BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=120"
        )
        filters.append(f"subtitles={sub_name}:force_style='{style}'")
    elif subtitles:
        print(f"تحذير: مش لاقي ملف الترجمة {subtitles}، هعمل الريل من غير نص.")

    command = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_path]
    if audio and os.path.exists(audio):
        command += ["-i", os.path.abspath(audio)]
    elif audio:
        print(f"تحذير: مش لاقي الفويس أوفر {audio}، هعمل الريل صامت.")

    command += ["-vf", ",".join(filters), "-r", "30",
                "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p"]

    has_audio = bool(audio) and os.path.exists(audio)
    if has_audio:
        command += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    command += ["-movflags", "+faststart", output_name]

    print("بجمّع الريل ...")
    result = subprocess.run(command, cwd=output_dir, capture_output=True, text=True)
    os.remove(list_path)
    if sub_name:
        os.remove(os.path.join(output_dir, sub_name))

    if result.returncode != 0:
        print("FFmpeg وقف. الرسالة:")
        print((result.stderr or "").strip()[-1500:])
        return False
    print(f"الريل جاهز: {os.path.join(output_dir, output_name)}")
    return True


def main() -> int:
    if shutil.which("ffmpeg") is None:
        print("FFmpeg مش موجود. سطّبه الأول (شوف START-HERE.md).")
        return 1

    items = collect_media(IMAGES_FOLDER)
    if not items:
        print(f"مفيش صور في المجلد: {IMAGES_FOLDER}")
        print("حط صورك فيه، أو غيّر IMAGES_FOLDER في الإعدادات.")
        return 1

    if VOICEOVER_AUDIO and os.path.exists(VOICEOVER_AUDIO):
        audio_length = probe_duration(VOICEOVER_AUDIO)
        if audio_length <= 0:
            print("مش عارف أقرا طول الفويس أوفر. اتأكد إن الملف سليم.")
            return 1
        seconds_each = audio_length / len(items)
        print(f"الفويس أوفر {audio_length:.1f} ثانية، يعني {seconds_each:.1f} ثانية لكل صورة.")
    else:
        seconds_each = float(SECONDS_PER_IMAGE)
        print(f"مفيش فويس أوفر، {seconds_each:.1f} ثانية لكل صورة.")

    return 0 if build(items, seconds_each, VOICEOVER_AUDIO, SUBTITLES_FILE, OUTPUT_FILE) else 1


if __name__ == "__main__":
    sys.exit(main())
