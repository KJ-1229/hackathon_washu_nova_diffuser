import subprocess
import threading
import time
import schedule
import pygame

# ===============================================
# Emotion → Scent Mapping
# ===============================================
emotion_map = {
    "stress": {
        "keywords": [
            "stress", "anxiety", "overwhelm", "pressure", "tension",
            "nervousness", "restlessness", "burnout", "fatigue",
            "worry", "frustration"
        ],
        "notes": {"forest": 0.15, "ocean": 0.2, "citrus": 0.25, "floral": 0.15, "musk": 0.15, "woody": 0.1}
    },
    "sadness": {
        "keywords": [
            "sadness", "loneliness", "grief", "hopelessness",
            "disappointment", "emptiness", "sorrow",
            "depression", "heartache", "nostalgia", "melancholy"
        ],
        "notes": {"forest": 0.1, "ocean": 0.25, "citrus": 0.05, "floral": 0.25, "musk": 0.2, "woody": 0.15}
    },
    "anger": {
        "keywords": [
            "anger", "irritation", "rage", "frustration",
            "annoyance", "resentment", "agitation",
            "bitterness", "hostility", "fury", "tension"
        ],
        "notes": {"forest": 0.2, "ocean": 0.1, "citrus": 0.3, "floral": 0.15, "musk": 0.15, "woody": 0.1}
    },
    "fear": {
        "keywords": [
            "fear", "worry", "panic", "insecurity", "unease",
            "dread", "apprehension", "nervousness",
            "doubt", "hesitation", "paranoia"
        ],
        "notes": {"forest": 0.25, "ocean": 0.25, "citrus": 0.1, "floral": 0.15, "musk": 0.15, "woody": 0.1}
    },
    "guilt": {
        "keywords": [
            "guilt", "shame", "regret", "self-blame", "embarrassment",
            "remorse", "inadequacy", "humiliation",
            "unworthiness", "failure", "burden"
        ],
        "notes": {"forest": 0.1, "ocean": 0.2, "citrus": 0.15, "floral": 0.25, "musk": 0.15, "woody": 0.15}
    },
    "confusion": {
        "keywords": [
            "confusion", "indecision", "doubt", "lost",
            "unclear", "overthinking", "stuck",
            "aimless", "distracted", "unstable"
        ],
        "notes": {"forest": 0.15, "ocean": 0.2, "citrus": 0.2, "floral": 0.2, "musk": 0.15, "woody": 0.1}
    },
    "constipated": {
        "keywords": ["constipated"],
        "notes": {"forest": 0.1, "ocean": 0.1, "citrus": 0.4, "floral": 0.2, "musk": 0.1, "woody": 0.1}
    }
}


# ===============================================
# Diffuser Logic
# ===============================================
last_spray_time = 0
spray_interval = 600  # 10 min

def spray_scent(category):
    global last_spray_time
    now = time.time()
    if now - last_spray_time < spray_interval:
        print("🕒 Spray cooldown active.")
        return
    if category not in emotion_map:
        return

    print(f"\n🌫️ SPRAY TRIGGERED — emotion: {category.upper()}")
    for note, ratio in emotion_map[category]["notes"].items():
        print(f"   → {note}: {ratio*100:.0f}%")
    last_spray_time = now

# ===============================================
# Health Reminders
# ===============================================
def breathing_reminder():
    print("🌬️ Deep breathing reminder — inhale... exhale...")

def water_reminder():
    print("💧 Drink some water reminder!")

def play_music():
    print("🎵 Playing relaxing music...")
    try:
        pygame.mixer.init()
        pygame.mixer.music.load("relax.mp3")  # place relax.mp3 in project root
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(1)
    except Exception as e:
        print("⚠️ Music playback error:", e)

# schedule every X minutes
schedule.every(20).minutes.do(breathing_reminder)
schedule.every(30).minutes.do(water_reminder)
schedule.every(60).minutes.do(play_music)

def schedule_loop():
    while True:
        schedule.run_pending()
        time.sleep(5)

# ===============================================
# Whisper Stream Listener
# ===============================================
def listen_to_whisper():
    process = subprocess.Popen(
        ["/Users/jaenyeonkim/whisper.cpp/whisper.cpp/whisper.cpp/build/bin/whisper-stream",
         "-m", "/Users/jaenyeonkim/whisper.cpp/whisper.cpp/whisper.cpp/models/ggml-medium.bin",
         "-l", "en"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

    print("🎧 Listening to Whisper stream...")
    for line in process.stdout:
        text = line.strip().lower()
        if not text or "[" not in text:
            continue
        print(f"🗣️ {text}")

        # emotion detection
        for category, data in emotion_map.items():
            if any(word in text for word in data["keywords"]):
                spray_scent(category)
                break

# ===============================================
# Main Program
# ===============================================
if __name__ == "__main__":
    print("🌿 Emotional Diffuser System Starting...")
    threading.Thread(target=schedule_loop, daemon=True).start()
    listen_to_whisper()
