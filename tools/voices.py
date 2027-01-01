"""python voices.py [name ...]   makes the spoken lines with Gemini TTS -> blender/out/voice/*.wav -> site/assets/sound/*.mp3. Skips what is there."""
import os, subprocess, sys, time, urllib.error
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, os.path.expanduser('~/.claude/skills/pinoy-3d-motion-factory/factory')); from gemini_tts import say
H = os.path.dirname(os.path.abspath(__file__)); W = H + '/../blender/out/voice'; M = H + '/../site/assets/sound'; os.makedirs(W, exist_ok=True)
A = ('Charon', 'booming sarcastic Filipino fight-night announcer, shouting, dramatic, Tagalog')
W1 = ('Puck', 'tired but funny Filipino worker heckling from the gallery, quick, Tagalog street tone'); W2 = ('Kore', 'sharp sarcastic Filipina office worker heckling, quick, Tagalog')
P1 = ('Orus', 'pompous elderly Filipino politician, panicking, high and breathless'); P2 = ('Fenrir', 'whiny nervous Filipino politician, screaming for help'); S = ('Algenib', 'deep arrogant Filipino house speaker through a loudspeaker, slow and menacing'); N = ('Achird', 'neutral polished Filipino TV news reporter')
L = dict(
 m5=('Para sa flood control project!', A), m5b=('Five hundred million, ito?!', A), m10=('Para sa mga suhol!', A), m15=('Para sa confidential funds!', A), m20=('Para sa mga ghost project!', A), m25=('Para sa mahal na bigas!', A), m30=('Para sa traffic sa EDSA!', A), m35=('Para sa mga political dynasty!', A), m35b=('Family business?!', A), m40=('Para sa buwis ng manggagawa!', A), m45=('Para sa mga pangakong napako!', A), m50=('Para sa lahat ng Pilipinong nagtatrabaho nang marangal!', A),
 rage=('Puno na ang salop!', A), rage2=('Pagod na ako magtrabaho!', A), boss=('Boss fight! The Honorable Final Boss!', A), adjourned=('Session adjourned!', A), quorum=('Quorum lost!', A),
 w_throw1=('Isoli mo ang pera ng bayan!', W1), w_throw2=('Saan napunta ang budget?', W2), w_throw3=('May resibo ka ba niyan?', W2), w_break1=("Tax ko rin naman 'yan!", W1), w_break2=("Overpriced din siguro 'to.", W2), w_break3=('Daanin natin sa bidding!', W1), w_run1=('Ay, biglang nagkasakit!', W2), w_run2=('May medical certificate na agad?', W1), w_run3=('Pupunta na naman sa ibang bansa!', W2), w_fake1=('Ayan na ang wheelchair!', W1), w_fake2=('Biglang naka-neck brace!', W2), w_hurt1=('Minimum wage na nga, masasaktan pa!', W1), w_hurt2=('Monday na naman bukas!', W2), w_hurt3=('Kakaltasan pa ng tax!', W1),
 p_chaos1=('Mister Speaker, the gorilla is out of order!', P1), p_chaos2=('I demand a congressional investigation!', P1), p_chaos3=('Who approved this gorilla?', P2), p_chaos4=('Can we negotiate?', P2), p_panic1=('I was never part of this administration!', P2), p_panic2=('Where is my security detail?', P1), p_panic3=('I yield my remaining time!', P2), p_panic4=('Motion to adjourn!', P1), p_panic5=('That banana was government property!', P1), p_fake=('Your Honor, I cannot recall.', P1),
 c1a=('Matagumpay pong natapos ang limang daang milyong pisong flood control project.', N), c1b=('Samantala, aprubado na ang dagdag allowance ng mga mambabatas.', N), c1c=('Bayad?', W1), c1d=('Sige na, pre. Naiintindihan kita.', W1),
 c2a=('Order! Order in the chamber! We are here to serve the Filipino people!', S), c2b=('Mister Speaker, is that in the budget?', P2), c2c=("Sino'ng nag-imbita sa COA?", ('Orus', 'frightened whisper, Filipino politician')),
 c6=('Your Honor, sino po ang mastermind?', P1), c7a=('Anong gagawin natin?', P1), c7b=('Magbuo tayo ng committee.', P2), c7c=('Magkano budget?', P1), c8=('Ito po ang completed bridge.', P2), c10=('Isang gorilya, nangunguna na sa presidential survey!', N), c11a=('Akala mo ba, ganun lang kadaling baguhin ang sistema?', S), c11b=('Pero bago tayo magsimula, lunch break muna.', S), b_term=('Unlimited term extension!', S), b_speech=('Let me finish my ten hour speech!', S), b_end=('Saging? Peace offering?', S),
 c12=('Tangina. Monday na naman.', ('Algieba', 'very deep, exhausted, gravelly, deadpan, slow sigh before speaking, Filipino worker')))
MODELS = ['gemini-3.1-flash-tts-preview', 'gemini-3.8-flash-lite-tts', 'gemini-2.5-flash-preview-tts', 'gemini-2.5-pro-preview-tts']; used = {}      # the free tier gives each model a few lines a day
def one(n):
    t, (v, style) = L[n]; w = f'{W}/{n}.wav'; m = f'{M}/v_{n}.mp3'
    for k in range(12):
        if os.path.exists(w): break
        used[n] = MODELS[0]
        try: say(t, v, style, w, MODELS[0])
        except urllib.error.HTTPError as e:
            b = e.read(); print(n, e.code, MODELS[:1], b[:200], flush=True)
            if e.code == 429 and b'per day' in b or e.code in (400, 404):
                if used[n] in MODELS and len(MODELS) > 1: MODELS.remove(used[n])
                elif len(MODELS) <= 1: break
            else: time.sleep(21 if e.code == 429 else 4)
        except Exception as e: print(n, repr(e)[:160]); time.sleep(4)
    if os.path.exists(w) and not os.path.exists(m):
        big = n[0] in 'mr' or n in ('boss', 'adjourned', 'quorum') or v == 'Algenib'; f = 'silenceremove=start_periods=1:start_threshold=-45dB,' + ('acompressor=threshold=-20dB:ratio=5,aecho=.8:.5:70:.25,' if big else '') + 'loudnorm=I=-15:TP=-1.5'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-af', f, '-ar', '44100', '-ac', '1', '-b:a', '80k', m], check=True)
    return n, os.path.exists(m)
with ThreadPoolExecutor(3) as x: r = list(x.map(one, sys.argv[1:] or L))
print('made', sum(b for _, b in r), 'of', len(r), 'missing', [a for a, b in r if not b])
