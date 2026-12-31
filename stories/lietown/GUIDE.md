# In This Town - how to make the next video cheaply

Series on Ryu & Lily (@RyuAndLily): block-people town, Ryu, Dad, a mayor, NPCs. Every episode: rule in 2 seconds, two twists, one joke, dad's line, phonk drop with the aura edit.

## Hard rules
- **55-58 s in total.** Over 60 s any Content ID claim blocks the Short worldwide (MATADORA did, Numbers had no claim).
- 9:16, 60 fps, 1080x1920. Voices are recorded by the owner: text first, his OK, then voices, then picture.
- Songs are never committed. They live in his Downloads (`*numbers*.mp3`, `*matadora*.mp3`).
- MATADORA: 130 BPM, silence 42.4-44.35 s, drop at 44.36 s. Cuts of the edit sit on its beats.
- Short dash "-", talk to the owner in plain Russian, one recommendation. Publishing only after his yes.

## Files
`people.py` looks and body, `acting.py` poses and speech, `city.py` + `sets.py` town and interiors, `scene.py` shots and choreography, `sound.py` cutting voices, effects, songs, `finish.py` camera hits, aura edit, `short.py` cut under a minute, `make.py` everything.

## New episode
1. Copy `scene.py`, `sound.py` (LINES), `voices/` into `stories/<name>/`; import people, acting, city, sets from here. Add only the new props.
2. `python sound.py` gives `marks.json` and `words.json`; hang every shot on the words, never on typed-in seconds.
3. Check with ONE sheet of stills (1-2 per shot, 540p), fix everything in one pass, one more sheet, push.
4. No full draft here: there is no GPU. The owner renders: `python stories/<name>/make.py` (85 s took him under an hour).

## Bugs already met
Camera behind a bystander, hands below the table, props with open ends, interiors without a ceiling, captions over faces (keep faces above 0.70 of the height), actors standing in the fence.
