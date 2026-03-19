import speech_recognition as sr 
 
def record_and_transcribe(): 
    print("  Type command + ENTER (or just press ENTER to use mic): ", end="") 
    typed = input().strip() 
    if typed: 
        return typed 
    try: 
        r = sr.Recognizer() 
        with sr.Microphone() as src: 
            r.adjust_for_ambient_noise(src, duration=0.3) 
