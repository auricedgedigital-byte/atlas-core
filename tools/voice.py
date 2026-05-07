"""
Atlas Voice — text to speech using Windows built-in neural voices
No API key needed. Works offline.
"""
import subprocess, os, tempfile

def speak(text, rate=170, volume=90):
    """
    Speak text using Windows SAPI (free, offline, built-in).
    rate: words per minute (default 170)
    volume: 0-100
    """
    # Sanitise text for PowerShell
    safe = text.replace('"', '`"').replace("'", "`'").replace("\n", " ")[:500]
    ps_script = f"""
Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$synth.Rate = {rate - 10}
$synth.Volume = {volume}
$synth.Speak("{safe}")
"""
    try:
        subprocess.run(
            ["powershell", "-Command", ps_script],
            capture_output=True, timeout=30
        )
    except Exception as e:
        print(f"  [voice error: {e}]")

def speak_async(text):
    """Speak without blocking the main thread."""
    import threading
    threading.Thread(target=speak, args=(text,), daemon=True).start()

def announce(text):
    """Short announcement — used for alerts and status updates."""
    speak_async(f"Atlas: {text}")
