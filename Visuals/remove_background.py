"""
تمبلت 3: شيل خلفية كل الصور في مجلد مرة واحدة.

بيستخدم rembg (مجاني، على جهازك، من غير إنترنت بعد أول تحميل للموديل).
قبل ما تشغّله:
  1. pip install "rembg[cpu,cli]"
  2. حط صورك في مجلد، وغيّر الإعدادات اللي تحت.
  3. شغّل:  python remove_background.py
"""

# ======================== الإعدادات ========================
INPUT_FOLDER = "images"                 # المجلد اللي فيه الصور الأصلية
OUTPUT_FOLDER = "images_no_bg"          # المجلد اللي هيتحفظ فيه الناتج
MODEL = "u2net"                         # u2net عام، isnet-general-use أدق للبشر
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp")
# ==========================================================

import os
import shutil
import subprocess
import sys


def find_images(folder: str) -> list:
    if not os.path.isdir(folder):
        return []
    return sorted(
        os.path.join(folder, name)
        for name in os.listdir(folder)
        if name.lower().endswith(IMAGE_EXTENSIONS)
    )


def main() -> int:
    if shutil.which("rembg") is None:
        print("rembg مش متسطّب.")
        print('شغّل الأمر ده الأول:  pip install "rembg[cpu,cli]"')
        return 1

    images = find_images(INPUT_FOLDER)
    if not images:
        print(f"مفيش صور في المجلد: {INPUT_FOLDER}")
        print("حط صورك فيه، أو غيّر INPUT_FOLDER في الإعدادات.")
        return 1

    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    print(f"لقيت {len(images)} صورة. ببدأ ...")

    failed = []
    for index, source in enumerate(images, start=1):
        name = os.path.splitext(os.path.basename(source))[0] + ".png"
        target = os.path.join(OUTPUT_FOLDER, name)
        result = subprocess.run(
            ["rembg", "i", "-m", MODEL, source, target],
            capture_output=True, text=True,
        )
        if result.returncode == 0:
            print(f"  [{index}/{len(images)}] {name}")
        else:
            print(f"  [{index}/{len(images)}] فشلت: {os.path.basename(source)}")
            failed.append(source)

    print(f"خلصت. الناتج في: {OUTPUT_FOLDER}")
    if failed:
        print(f"صور فشلت ({len(failed)}):")
        for item in failed:
            print(f"  - {item}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
