import asyncio
import websockets
import json
import time
import threading
import RPi.GPIO as GPIO
import sounddevice as sd
import numpy as np
from gtts import gTTS
import os

# ------------------------------------
# GPIO SETUP
# ------------------------------------
diffuser_pins = [5, 6, 13, 19, 26, 21]  # example GPIO pins for 6 diffusers
GPIO.setmode(GPIO.BCM)
for pin in diffuser_pins:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)

# Set up PWM for proportional spray control
diffuser_pwms = [GPIO.PWM(pin, 100) for pin in diffuser_pins]
for pwm in diffuser_pwms:
    pwm.start(0)

# ------------------------------------
# SPRAY CONTROL FUNCTION
# ------------------------------------
def spray(notes):
    """
    notes: dictionary from Mac, ex: {"forest": 0.2, "ocean": 0.1, ...}
    Each key maps to one diffuser nozzle (PWM duty cycle)
    """
    print(f"🌫️ Received scent mix: {notes}")
    all_notes = list(notes.keys())
    for i, pwm in enumerate(diffuser_pwms):
        if i < len(all_notes):
            ratio = notes[all_notes[i]]
            pwm.ChangeDutyCycle(ratio * 100)
    time.sleep(5)  # spray duration
    for pwm in diffuser_pwms:
        pwm.ChangeDutyCycle(0)

# ------------------------------------
# VOICE ALERTS
# ------------------------------------
def speak(text):
    print(f"🔊 Speaking: {text}")
    tts = gTTS(text)
    tts.save("alert.mp3")
    os.system("mpg123 alert.mp3")

def periodic_alerts():
    while True:
        time.sleep(20 * 60)  # every 20 min
        speak("Take a deep breath.")
        time.sleep(10 * 60)
        speak("Drink some water.")

# ------------------------------------
# MICROPHONE STREAMING (optional)
# ------------------------------------
samplerate = 16000
def stream_microphone(ws):
    """Continuously record audio and send chunks to Mac (optional)."""
    def callback(indata, frames, time_info, status):
        audio_bytes = indata.tobytes()
        try:
            asyncio.run_coroutine_threadsafe(
                ws.send(audio_bytes), asyncio.get_event_loop()
            )
        except:
            pass

    with sd.InputStream(samplerate=samplerate, channels=1, callback=callback):
        while True:
            time.sleep(1)

# ------------------------------------
# WEBSOCKET CLIENT
# ------------------------------------
async def connect_to_mac():
    uri = "ws://192.168.0.100:8765"  # 👈 change to your Mac's local IP address
    async with websockets.connect(uri, max_size=None) as ws:
        print("✅ Connected to Emotional Diffuser main controller.")
        threading.Thread(target=periodic_alerts, daemon=True).start()
        # Optional: send mic stream to Mac
        # threading.Thread(target=stream_microphone, args=(ws,), daemon=True).start()

        async for msg in ws:
            try:
                data = json.loads(msg)
                if "notes" in data:
                    spray(data["notes"])
            except Exception as e:
                print("⚠️ Error processing message:", e)

# ------------------------------------
# MAIN
# ------------------------------------
if __name__ == "__main__":
    print("🍓 Raspberry Pi Diffuser Controller starting...")
    try:
        asyncio.run(connect_to_mac())
    except KeyboardInterrupt:
        GPIO.cleanup()
        print("🛑 Stopped and cleaned up GPIO.")
