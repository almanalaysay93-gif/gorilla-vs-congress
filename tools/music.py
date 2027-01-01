"""python music.py   two instrumental tracks with the local ACE-Step in ComfyUI. Starts ComfyUI itself if it is not running and closes only the one it started."""
import glob, json, os, subprocess, time, urllib.request as U
R = 'D:/ComfyUI_windows_portable'; H = os.path.dirname(os.path.abspath(__file__)); up = lambda: U.urlopen('http://127.0.0.1:8188/system_stats', timeout=3).read(); p = None
try: up()
except Exception:
    p = subprocess.Popen([R + '/python_embeded/python.exe', '-s', 'ComfyUI/main.py', '--windows-standalone-build', '--disable-auto-launch'], cwd=R, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(90):
        try: up(); break
        except Exception: time.sleep(2)
src = max((f for f in glob.glob(R + '/ComfyUI/output/audio/kamote*.flac')), key=os.path.getmtime)
base = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format_tags=prompt', '-of', 'default=nw=1:nk=1', src], capture_output=True, text=True, encoding='utf-8').stdout)
T = {'fight': (118, 'D minor', 'Instrumental, dark comic orchestral action, pizzicato strings, sneaky bassoon, heavy tuba and low brass stomps, rondalla bandurria riffs, kulintang gongs, big kick drum and snare, gritty hip-hop beat, 2000s crime game soundtrack, no vocals'),
     'boss': (138, 'C minor', 'Instrumental, epic mock-heroic orchestral boss battle, pipe organ, pounding taiko drums, aggressive low brass ostinato, distorted bass, choir pads, kulintang gongs, marching snare, dramatic Filipino action movie, no vocals')}
ids = {}
for n, (bpm, key, tags) in T.items():
    w = json.loads(json.dumps(base))
    for v in w.values():
        i = v['inputs']
        if 'tags' in i: i.update(tags=tags, lyrics='[Instrumental]', bpm=bpm, keyscale=key, duration=80.0, seed=50 + bpm, language='en')
        if 'seconds' in i: i['seconds'] = 80.0
        if 'seed' in i: i['seed'] = 50 + bpm
        if 'filename_prefix' in i: i['filename_prefix'] = 'audio/gvc_' + n
    ids[n] = json.load(U.urlopen(U.Request('http://127.0.0.1:8188/prompt', json.dumps({'prompt': w}).encode(), {'Content-Type': 'application/json'})))['prompt_id']
for n, i in ids.items():
    for _ in range(300):
        h = json.load(U.urlopen('http://127.0.0.1:8188/history/' + i))
        if i in h: print(n, h[i]['status']['status_str']); break
        time.sleep(2)
    f = max(glob.glob(R + f'/ComfyUI/output/audio/gvc_{n}*'), key=os.path.getmtime); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-af', 'silenceremove=start_periods=1:start_threshold=-40dB,loudnorm=I=-17:TP=-1.5', '-ar', '44100', '-b:a', '112k', f'{H}/../site/assets/sound/bgm_{n}.mp3'], check=True); print('ok', n)
if p: p.terminate()
