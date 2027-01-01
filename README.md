# Gorilla vs. Congress

**Play: https://almanalaysay93-gif.github.io/gorilla-vs-congress/**

```
node start.mjs
```

Then open http://localhost:5220. Sources and licences: `site/assets/credits.txt`.

| Command | What for |
|---|---|
| `node tests/fight.mjs 1,2` | the bot fights whole sessions without a picture |
| `python tools/check.py full OUT.jpg` | whole session with every scene |
| `python tools/check.py phone OUT.jpg` / `safari` / `speed` | HUD overlap, Safari engine, frame times |
| `python tools/real.py OUT.jpg` | real keys and mouse in real time |
| `blender/*.py`, then `node blender/pack.mjs` | models again from `../outputs` (see first line of each file) |
