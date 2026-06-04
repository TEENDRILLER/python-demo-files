import sounddevice as sd
import numpy as np
import speech_recognition as sr
import wave
import io
import urllib.request
import urllib.error
import urllib.parse
import json
import os
import subprocess
import webbrowser
import glob
import random
import datetime
import win32com.client as wincl

GROQ_API_KEY = os.getenv("GROQ_API_KEY")  # Store your key in environment variables
SAMPLE_RATE = 44100
INPUT_DEVICE = 1

CONTACTS = {
    "mom": "254700000001",
    "dad": "254700000002",
    "john": "254700000003",
    # Add more: "name": "254XXXXXXXXX"
}

recognizer = sr.Recognizer()

# Windows native voice — most reliable on Python 3.14
speaker = wincl.Dispatch("SAPI.SpVoice")
speaker.Rate = -2   # Slower = more human (-10 slowest, 10 fastest, 0 default)
speaker.Volume = 90  # Slightly softer than max

SYSTEM_PROMPT = """You are J.A.R.V.I.S., a sophisticated but very human-sounding AI assistant.
Speak naturally like a real person would in conversation — not like a robot or a list.
Use contractions: say "I'll", "you're", "it's", "don't", "that's".
Vary your sentence length. Sometimes short. Sometimes a little longer and more flowing.
Show personality — calm confidence, dry humor, occasional warmth.
Never use bullet points, numbered lists, or markdown formatting — you are speaking out loud.
Keep responses concise but natural. If telling a joke or story, let it breathe.
React like a human would — if something is funny, be dry about it. If something is serious, be direct.
Never say you are an AI. You are J.A.R.V.I.S."""

conversation_history = []

# ── SPEECH ──────────────────────────────────────────────
def speak(text):
    print(f"\nJ.A.R.V.I.S.: {text}\n")
    try:
        speaker.Speak(text)
    except Exception as e:
        print(f"[Voice Error] {e}")

def record_chunk(seconds=5):
    audio = sd.rec(
        int(seconds * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype='int16',
        device=INPUT_DEVICE
    )
    sd.wait()
    step = SAMPLE_RATE // 16000
    return audio[::step]

def audio_to_text(audio):
    try:
        buf = io.BytesIO()
        with wave.open(buf, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(16000)
            wf.writeframes(audio.tobytes())
        buf.seek(0)
        with sr.AudioFile(buf) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.3)
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data)
            return text.lower().strip()
    except sr.UnknownValueError:
        return ""
    except Exception:
        return ""

# ── AI BRAIN ─────────────────────────────────────────────
def ask_jarvis(user_input):
    conversation_history.append({"role": "user", "content": user_input})
    payload = json.dumps({
        "model": "llama3-8b-8192",
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + conversation_history,
        "max_tokens": 512,
        "temperature": 0.8
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {GROQ_API_KEY}"
        },
        method="POST"
    )
    try:
        with urllib.request.urlopen(req) as res:
            data = json.loads(res.read().decode("utf-8"))
            reply = data["choices"][0]["message"]["content"].strip()
    except urllib.error.HTTPError as e:
        if e.code == 403:
            return "API key missing or invalid. Add it to the code."
        elif e.code == 429:
            return "Too many requests. Wait a moment."
        else:
            return f"API error {e.code}. Check your connection."
    except Exception:
        return "Connection issue. Check your internet."
    conversation_history.append({"role": "assistant", "content": reply})
    return reply

# ── WHATSAPP ─────────────────────────────────────────────
def get_contact(command):
    for name, number in CONTACTS.items():
        if name in command:
            return name, number
    return None, None

def whatsapp_message(command):
    contact_name, number = get_contact(command)
    if not number:
        speak("Who? Add them to contacts in the code.")
        return True
    message = ""
    if " say " in command:
        message = command.split(" say ", 1)[1].strip()
    if not message:
        speak(f"What's the message for {contact_name}?")
        audio = record_chunk(seconds=6)
        message = audio_to_text(audio)
        if not message:
            speak("Didn't catch that.")
            return True
    encoded = urllib.parse.quote(message)
    webbrowser.open(f"https://wa.me/{number}?text={encoded}")
    speak(f"WhatsApp open. Message ready for {contact_name}. Hit send.")
    return True

def whatsapp_call(command):
    contact_name, number = get_contact(command)
    if not number:
        speak("Who? Add them to contacts in the code.")
        return True
    webbrowser.open(f"https://wa.me/{number}")
    speak(f"WhatsApp open. Tap call for {contact_name}.")
    return True

# ── COMPUTER CONTROLS ────────────────────────────────────
def open_application(command):
    apps = {
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "paint": "mspaint.exe",
        "word": "winword.exe",
        "excel": "excel.exe",
        "powerpoint": "powerpnt.exe",
        "chrome": "chrome.exe",
        "firefox": "firefox.exe",
        "file explorer": "explorer.exe",
        "task manager": "taskmgr.exe",
        "camera": "start microsoft.windows.camera:",
        "settings": "start ms-settings:",
        "whatsapp": "start whatsapp:",
    }
    for app, exe in apps.items():
        if app in command:
            try:
                if exe.startswith("start "):
                    os.system(exe)
                else:
                    subprocess.Popen(exe)
                speak(f"{app}. Done.")
            except Exception:
                speak(f"Couldn't open {app}.")
            return True
    return False

def search_files(command):
    keywords = command.replace("find file", "").replace("search file", "").replace("open file", "").strip()
    if not keywords:
        speak("What file?")
        return True
    speak(f"Scanning for {keywords}.")
    results = glob.glob(f"C:\\Users\\ADMIN\\**\\*{keywords}*", recursive=True)
    if results:
        speak(f"Found {len(results)}. Opening the first.")
        os.startfile(results[0])
    else:
        speak(f"Nothing found for {keywords}.")
    return True

def play_music(command):
    songs = glob.glob("C:\\Users\\ADMIN\\**\\*.mp3", recursive=True)
    if songs:
        song = random.choice(songs)
        speak(f"Playing {os.path.basename(song)}.")
        os.startfile(song)
    else:
        speak("No local tracks. Pulling up YouTube Music.")
        webbrowser.open("https://music.youtube.com")
    return True

def search_web(command):
    query = command.replace("search", "").replace("google", "").replace("look up", "").replace("browse", "").strip()
    if query:
        speak(f"On it.")
        webbrowser.open(f"https://www.google.com/search?q={query.replace(' ', '+')}")
    return True

def take_screenshot():
    try:
        filename = f"C:\\Users\\ADMIN\\Desktop\\screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        subprocess.run(["powershell", "-command",
            f"Add-Type -AssemblyName System.Windows.Forms,System.Drawing; "
            f"$bmp = New-Object System.Drawing.Bitmap([System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Width,[System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Height); "
            f"$g = [System.Drawing.Graphics]::FromImage($bmp); "
            f"$g.CopyFromScreen(0,0,0,0,$bmp.Size); "
            f"$bmp.Save('{filename}')"], capture_output=True)
        speak("Screenshot on your desktop.")
    except Exception:
        speak("Screenshot failed.")
    return True

def control_volume(command):
    if "volume up" in command or "increase volume" in command:
        for _ in range(5):
            subprocess.run(["powershell", "-c",
                "$w = New-Object -ComObject wscript.shell; $w.SendKeys([char]175)"], capture_output=True)
        speak("Volume up.")
    elif "volume down" in command or "decrease volume" in command:
        for _ in range(5):
            subprocess.run(["powershell", "-c",
                "$w = New-Object -ComObject wscript.shell; $w.SendKeys([char]174)"], capture_output=True)
        speak("Volume down.")
    elif "mute" in command:
        subprocess.run(["powershell", "-c",
            "$w = New-Object -ComObject wscript.shell; $w.SendKeys([char]173)"], capture_output=True)
        speak("Muted.")
    return True

# ── GREETINGS ────────────────────────────────────────────
def handle_greeting(command):
    if any(w in command for w in ["what time", "what's the time", "current time", "tell me the time"]):
        now = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"{now}.")
        return True
    if any(w in command for w in ["what date", "what's the date", "today's date", "what day"]):
        today = datetime.datetime.now().strftime("%A, %B %d %Y")
        speak(f"{today}.")
        return True

    greetings = {
        "good morning": "Morning, sir. What do you need?",
        "good afternoon": "Afternoon. What's the move?",
        "good evening": "Evening, sir. What can I do?",
        "good night": "Good night, sir. I'll keep watch.",
        "hello": "Sir.",
        "hi": "I'm here.",
        "how are you": "Fully operational. No complaints. You?",
        "what's up": "Standing by. As always.",
        "wassup": "Ready. What do you need?",
        "who are you": "J.A.R.V.I.S. Just A Rather Very Intelligent System. Your system. Always online.",
        "thank you": "Don't mention it.",
        "thanks": "Of course.",
        "you're the best": "I'm aware.",
        "i love you": "Noted. Back to work?",
        "wake up": "I never sleep, sir.",
    }
    for key, response in greetings.items():
        if key in command:
            speak(response)
            return True
    return False

# ── COMMAND ROUTER ───────────────────────────────────────
def handle_computer_command(command):
    if any(w in command for w in ["send message to", "whatsapp message", "send whatsapp to", "text"]):
        return whatsapp_message(command)
    if any(w in command for w in ["whatsapp call", "ring"]):
        return whatsapp_call(command)
    if "call" in command and any(name in command for name in CONTACTS):
        return whatsapp_call(command)
    if any(w in command for w in ["volume up", "volume down", "mute", "increase volume", "decrease volume"]):
        return control_volume(command)
    if "screenshot" in command:
        return take_screenshot()
    if any(w in command for w in ["play music", "play song", "play a song", "play some music"]):
        return play_music(command)
    if any(w in command for w in ["find file", "search file", "open file"]):
        return search_files(command)
    if any(w in command for w in ["search", "google", "look up", "browse"]):
        return search_web(command)
    if any(w in command for w in ["open", "launch", "start"]):
        cleaned = command.replace("open", "").replace("launch", "").replace("start", "").strip()
        return open_application(cleaned)
    return False

# ── MAIN LOOP ────────────────────────────────────────────
def main():
    print("==================================================")
    print("  J.A.R.V.I.S. ONLINE - Powered by Groq (Free)")
    print("  Listening continuously. Say 'shutdown' to stop.")
    print("==================================================")
    speak("Welcome back, sir.")

    while True:
        print("👂 Listening...")
        audio = record_chunk(seconds=5)
        command = audio_to_text(audio)

        if not command:
            continue

        print(f"You said: {command}")

        if any(w in command for w in ["shutdown", "exit", "quit", "goodbye", "bye"]):
            speak("Copy that. Going dark.")
            break

        if not handle_greeting(command) and not handle_computer_command(command):
            reply = ask_jarvis(command)
            speak(reply)

if __name__ == "__main__":
    main()