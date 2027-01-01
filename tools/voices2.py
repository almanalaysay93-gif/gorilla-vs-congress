"""The rest of the lines: models that take the style inside the text, then the free Microsoft Filipino voices. Uses the list in voices.py."""
import asyncio, base64, json, os, subprocess, sys, time, urllib.request, urllib.error, wave
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voices.py'), encoding='utf-8').read().split("with ThreadPoolExecutor(3)")[0]; exec(src)
from gemini_tts import key
def ask(model, text, voice, style, out):
    b = {'contents': [{'parts': [{'text': f'Say this as a {style}: {text}'}]}], 'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}}
    r = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent', json.dumps(b).encode(), {'x-goog-api-key': key(), 'Content-Type': 'application/json'})
    for i in range(6):
        try: j = json.load(urllib.request.urlopen(r, timeout=90)); break
        except urllib.error.HTTPError: raise
        except Exception:
            if i == 5: raise
            time.sleep(1.5)
    d = base64.b64decode(j['candidates'][0]['content']['parts'][0]['inlineData']['data']); w = wave.open(out, 'wb'); w.setparams((1, 2, 24000, 0, 'NONE', '')); w.writeframes(d); w.close()
todo = [n for n in L if not os.path.exists(f'{W}/{n}.wav')]; first = ['c12', 'c2a', 'c11a', 'c11b', 'c1a', 'c1b', 'b_term', 'b_speech', 'b_end', 'c6', 'c7a', 'c7b', 'c7c', 'c8', 'c10', 'c2b', 'c2c', 'c1c', 'c1d', 'p_fake']; todo.sort(key=lambda n: first.index(n) if n in first else 99); print('todo', len(todo), flush=True)
for model in ('gemini-2.5-flash-preview-tts', 'gemini-3.1-flash-tts-preview', 'gemini-2.5-pro-preview-tts'):
    miss = 0
    while todo and miss < 3:
        n = todo[0]; t, (v, style) = L[n]
        try: ask(model, t, v, style, f'{W}/{n}.wav'); print('ok', model, n, flush=True); todo.pop(0); miss = 0
        except urllib.error.HTTPError as e:
            b = e.read(); print(model, n, e.code, b[:220], flush=True); miss += 1
            if b'PerDay' in b or b'per day' in b or e.code in (400, 403, 404): break
            time.sleep(21)
        except Exception as e: print(n, repr(e)[:120], flush=True); miss += 1
import edge_tts
for n in todo:
    t, (v, style) = L[n]; female = v == 'Kore'
    try: asyncio.run(edge_tts.Communicate(t, 'fil-PH-BlessicaNeural' if female else 'fil-PH-AngeloNeural', rate='+12%', pitch={'Algenib': '-22Hz', 'Algieba': '-30Hz', 'Orus': '+6Hz', 'Fenrir': '+22Hz', 'Charon': '-10Hz'}.get(v, '+0Hz')).save(f'{W}/{n}.mp3')); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/{n}.mp3', f'{W}/{n}.wav'], check=True); print('edge', n, flush=True)
    except Exception as e: print('edge failed', n, repr(e)[:120], flush=True)
for n in L: 
    if os.path.exists(f'{W}/{n}.wav'): one(n)
print('have', sum(os.path.exists(f'{M}/v_{n}.mp3') for n in L), 'of', len(L))
