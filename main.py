"""
Voice AI Assistant — Full Prototype
Run: python main.py
"""

import time
from stt import record_and_transcribe
from intent import classify_intent
from router import route_action
from tts import speak

def run():
    speak("Voice assistant ready. Say a command.")
    print("\n🎤 Voice Assistant Started")
    print("=" * 45)

    while True:
        try:
            print("\n[Listening...]")
            text = record_and_transcribe()

            if not text:
                continue

            print(f"  You said: \"{text}\"")

            # Exit commands
            if any(w in text.lower() for w in ["exit", "quit", "stop", "bye"]):
                speak("Goodbye.")
                print("  Exiting.")
                break

            # Classify intent
            print("  Classifying intent...")
            intent = classify_intent(text)
            print(f"  Intent: {intent}")

            # Execute action
            result = route_action(intent)
            print(f"  Result: {result}")

            # Speak feedback
            speak(result)

            time.sleep(0.5)

        except KeyboardInterrupt:
            speak("Stopped.")
            print("\n  Interrupted.")
            break
        except Exception as e:
            print(f"  Error: {e}")
            speak("Sorry, something went wrong.")

if __name__ == "__main__":
    run()
