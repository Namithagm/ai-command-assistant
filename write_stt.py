f = open('stt.py', 'w') 
code = 'import speech_recognition as sr\n\ndef record_and_transcribe():\n    typed = input("  Type command: ").strip()\n    if typed:\n        return typed\n    try:\n        r = sr.Recognizer()\n        with sr.Microphone() as src:\n            r.adjust_for_ambient_noise(src)\n            audio = r.listen(src, timeout=5)\n        return r.recognize_google(audio)\n    except:\n        return input("  > ").strip()\n' 
f.write(code.replace('\\n', chr(10))) 
f.close() 
