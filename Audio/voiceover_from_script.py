"""
تمبلت 2: من سكربت مكتوب لفويس أوفر جاهز.

بيستخدم Piper (مجاني، على جهازك، من غير إنترنت).
قبل ما تشغّله:
  1. pip install piper-tts
  2. نزّل صوت عربي:  python3 -m piper_tts.download_voices ar_JO-kareem-medium
  3. غيّر الإعدادات اللي تحت.
  4. شغّل:  python voiceover_from_script.py
"""

# ======================== الإعدادات ========================
SCRIPT_FILE = "script.txt"                  # ملف النص اللي هيتقري
VOICE = "ar_JO-kareem-medium"               # اسم الصوت من Piper
OUTPUT_AUDIO = "voiceover.mp3"              # اسم ملف الصوت الناتج
SPEED = 1.0                                 # سرعة الكلام: 0.9 أبطأ، 1.1 أسرع
ADD_PAUSE_BETWEEN_SENTENCES = 0.3           # ثواني سكوت بين الجمل
# ==========================================================

import os
import shutil
import subprocess
import sys
import tempfile


def check_tools() -> bool:
    if shutil.which("ffmpeg") is None:
        print("FFmpeg مش موجود. سطّبه الأول (شوف START-HERE.md).")
        return False
    return True


def run_piper(text_path: str, raw_wav: str) -> bool:
    command = [
        sys.executable, "-m", "piper_tts",
        "-m", VOICE,
        "--input-file", text_path,
        "--length-scale", str(round(1.0 / SPEED, 3)),
        "--sentence-silence", str(ADD_PAUSE_BETWEEN_SENTENCES),
        "-f", raw_wav,
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        print("Piper رفض يشتغل. الرسالة:")
        print((result.stderr or result.stdout).strip()[-800:])
        print(f"اتأكد إن الصوت متحمّل: python3 -m piper_tts.download_voices {VOICE}")
        return False
    return True


def normalize(raw_wav: str, final_audio: str) -> bool:
    command = [
        "ffmpeg", "-y", "-i", raw_wav,
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar", "44100", "-b:a", "192k", final_audio,
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        print("FFmpeg وقف. الرسالة:")
        print((result.stderr or "").strip()[-800:])
        return False
    return True


def main() -> int:
    if not check_tools():
        return 1
    if not os.path.exists(SCRIPT_FILE):
        print(f"مش لاقي ملف النص: {SCRIPT_FILE}")
        print("حط النص في ملف بنفس الاسم، أو غيّر SCRIPT_FILE في الإعدادات.")
        return 1

    with tempfile.TemporaryDirectory() as temp_dir:
        raw_wav = os.path.join(temp_dir, "raw.wav")
        print(f"بقرا النص بصوت: {VOICE} ...")
        if not run_piper(SCRIPT_FILE, raw_wav):
            return 1
        print("بظبط مستوى الصوت ...")
        if not normalize(raw_wav, OUTPUT_AUDIO):
            return 1

    print(f"تم. الفويس أوفر في: {OUTPUT_AUDIO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
