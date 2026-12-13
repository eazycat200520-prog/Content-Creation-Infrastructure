"""
تمبلت 1: من فكرة لسكربت كامل.

بيشتغل مع Ollama (مجاني، على جهازك، من غير إنترنت).
قبل ما تشغّله:
  1. نزّل Ollama من ollama.com/download وشغّله.
  2. نزّل موديل:  ollama pull qwen2.5:7b
  3. غيّر الإعدادات اللي تحت.
  4. شغّل:  python generate_script.py
"""

# ======================== الإعدادات ========================
IDEA = "إعلان عن تطبيق بيوفر وقت الموظفين في الفنادق"   # فكرة الفيديو بكلامك
TONE = "عامي مصري، خفيف، فيه معلومة مفيدة"              # نبرة الكلام
SECONDS = 30                                            # طول الفيديو بالثواني
AUDIENCE = "أصحاب الفنادق والمطاعم"                      # لمين الكلام
MODEL = "qwen2.5:7b"                                    # أي موديل عندك في: ollama list
OLLAMA_URL = "http://localhost:11434/api/generate"       # سيبها زي ما هي
OUTPUT_FILE = "script.txt"                              # اسم ملف الناتج
# ==========================================================

import json
import sys
import urllib.error
import urllib.request

PROMPT = f"""اكتب سكربت فيديو قصير.

الفكرة: {IDEA}
الجمهور: {AUDIENCE}
النبرة: {TONE}
الطول: حوالي {SECONDS} ثانية (حوالي {int(SECONDS * 2.5)} كلمة).

المطلوب:
- قسّمه على مشاهد، كل مشهد له عنوان صغير وسطر واحد يوصف الصورة أو الحركة.
- اكتب الكلام اللي هيتقال زي ما هو، بالعامية.
- أول 3 ثواني لازم تشد المشاهد.
- آخر سطر يكون دعوة واضحة للتصرف.
- مفيش حشو ومفيش مقدمات."""


def ask_ollama(prompt: str, model: str) -> str:
    body = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode("utf-8")
    request = urllib.request.Request(
        OLLAMA_URL, data=body, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=600) as response:
        return json.loads(response.read().decode("utf-8"))["response"]


def main() -> int:
    print(f"بكتب السكربت بالموديل: {MODEL} ... (ممكن ياخد دقيقة)")
    try:
        text = ask_ollama(PROMPT, MODEL)
    except urllib.error.URLError:
        print("مش لاقي Ollama شغال على الجهاز.")
        print("شغّل Ollama الأول، وبعدها جرّب تاني.")
        print(f"لو الموديل مش موجود: ollama pull {MODEL}")
        return 1

    with open(OUTPUT_FILE, "w", encoding="utf-8") as handle:
        handle.write(text.strip() + "\n")

    print(f"تم. السكربت في: {OUTPUT_FILE}")
    print("-" * 40)
    print(text.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
