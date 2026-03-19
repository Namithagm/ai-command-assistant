import speech_recognition as sr

def record_and_transcribe():
    typed = input("  Type command: ").strip()
    if typed:
        return typed
    try:
        r = sr.Recognizer()
        with sr.Microphone() as src:
            r.adjust_for_ambient_noise(src)
            audio = r.listen(src, timeout=5)
        return r.recognize_google(audio)
    except:
        return input("  > ").strip()