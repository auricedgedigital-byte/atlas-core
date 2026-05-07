import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agents.atlas_brain import think, reset
from tools.voice import announce, speak_async

BANNER = """
=======================================================
  ATLAS — AuricEdge Agent System
  Commands: reset, voice on/off, quit
=======================================================
"""

voice_on = False  # set to True to enable voice by default

def main():
    global voice_on
    print(BANNER)
    greeting = "I'm online. What are we working on?"
    print(f"Atlas: {greeting}\n")
    if voice_on:
        announce(greeting)

    while True:
        try:
            user_input = input("You: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ["quit", "exit", "bye"]:
                farewell = "Shutting down. Progress saved."
                print(f"Atlas: {farewell}")
                if voice_on:
                    announce(farewell)
                break
            if user_input.lower() == "reset":
                reset()
                print("Atlas: Memory cleared. Fresh start.")
                continue
            if user_input.lower() == "voice on":
                voice_on = True
                announce("Voice enabled.")
                print("Atlas: Voice enabled.")
                continue
            if user_input.lower() == "voice off":
                voice_on = False
                print("Atlas: Voice disabled.")
                continue

            print("Atlas: [thinking...]")
            response, _, _ = think(user_input)
            clean = response.strip()
            print(f"\nAtlas: {clean}\n")
            if voice_on:
                speak_async(clean[:400])

        except KeyboardInterrupt:
            print("\nAtlas: Goodbye.")
            break
        except Exception as e:
            print(f"\n[Error: {e}]\n")

if __name__ == "__main__":
    main()
