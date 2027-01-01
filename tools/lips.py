"""python tools/lips.py   mouth shapes for every voice clip of a member, read from the sound by Rhubarb (the program inside the Rhubarb Lip Sync add-on for Blender) -> site/assets/lips.json"""
import glob, json, os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
R = os.path.expandvars(r'%APPDATA%\Blender Foundation\Blender\5.3\extensions\user_default\rhubarb_lipsync\bin\rhubarb.exe'); H = os.path.dirname(os.path.abspath(__file__)) + '/../'
def one(f):
    n = os.path.basename(f)[2:-4]; w = os.path.join(tempfile.gettempdir(), f'lip_{n}.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ac', '1', '-ar', '16000', w], check=True)
    r = subprocess.run([R, '-r', 'phonetic', '-f', 'json', w], capture_output=True, text=True); os.remove(w); return n, [[round(c['start'], 2), c['value']] for c in json.loads(r.stdout)['mouthCues']]
L = [f for f in glob.glob(H + 'site/assets/sound/v_*.mp3') if os.path.basename(f)[2:4] in ('p_', 'b_') or os.path.basename(f)[2:-4] in ('c1a', 'c1b', 'c1d', 'c1c', 'c2a', 'c2b', 'c2c', 'c6', 'c7a', 'c7b', 'c7c', 'c8', 'c10', 'c11a', 'c11b')]
with ThreadPoolExecutor(6) as x: d = dict(x.map(one, L))
json.dump(d, open(H + 'site/assets/lips.json', 'w'), separators=(',', ':')); print(len(d), 'clips', os.path.getsize(H + 'site/assets/lips.json'), 'bytes', d['c8'][:12])
