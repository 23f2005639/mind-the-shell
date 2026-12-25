# Doomverse: Mind the Shell

Notes for people who have never opened a terminal: Linux, codes, files, websites and detective work, told from zero, with
true stories, 36 short films with a voice, a small Linux terminal with 38 exercises that runs inside the page, and a practice machine of your own.

**Read the notes: https://23f2005639.github.io/mind-the-shell/**

**Type along, nothing to install: https://23f2005639.github.io/mind-the-shell/terminal.html**

## Get the practice machine

A small Ubuntu Linux in a box, with every exercise from the notes and the Night Canteen, a practice website that is broken on purpose.
You need Docker and git. Step by step for each system: [Windows](https://23f2005639.github.io/mind-the-shell/setup.html#windows),
[Mac](https://23f2005639.github.io/mind-the-shell/setup.html#mac), [Linux](https://23f2005639.github.io/mind-the-shell/setup.html#linux).

```sh
git clone https://github.com/23f2005639/mind-the-shell.git
cd mind-the-shell
./start.sh
```

| | |
|---|---|
| Leave, come back | `exit`, `./start.sh` |
| The practice website | http://localhost:8080 |
| Log in over ssh | `ssh student@localhost -p 2222`, password `student` |
| Broke something? | `reset-files` inside, or `./start.sh fresh` for a new machine |
| Switch off, delete | `./start.sh stop`, `./start.sh remove` |

Only your own computer can reach the machine. Leave it that way: the website's mistakes are real. Try these tricks only on machines
that are yours, or where the owner said yes.

## What is where

| Folder | |
|---|---|
| `machine/`, `web/`, `Dockerfile` | the practice machine, its exercises and the Night Canteen |
| `docs/` | the finished website, served by GitHub Pages |
| `docs/shell/`, `src/shell/` | the terminal inside the page, and its tests |
| `src/` | the notes (`pages/`), the films (`films/`: 3D scenes in three.js, one small program per film; `lines.json` is what the voice says), Doctor Doom and his castle (`art/`), the case photos with their credits (`photos/`) and the builder |

To change a page, edit `src/pages/*.md`, then:

```sh
uv run --with markdown src/build.py              # builds docs/, and stops at a broken link
./start.sh fresh && python3 src/check.py         # types every command of the notes into the machine and compares the answers
docker exec mind-the-shell python3 /srv/canteen/app.py --test
node src/shell/test.mjs                          # the same commands and all exercises, in the small terminal. With mind-the-shell behind it: compared with the real machine
node src/shell/ui.mjs                            # the terminal in Chromium and Firefox, used by hand
```

**The small terminal** has no server: a shell written in JavaScript ([just-bash](https://github.com/vercel-labs/just-bash) by Vercel, Apache 2.0) works on a copy of the practice machine's
files, inside the reader's own browser. `machine.js` adds what a student expects around it (rights, running programs, `less`, `nano`, a word of help after a typical mistake), `worker.js` keeps it away
from the page so that nothing can hang, `terminal.js` is what you see, and `exercises.js` holds the exercises: a new one is one more entry there. After changing files in `machine/`, run
`python3 src/shell/snapshot.py`. `src/shell/vendor.sh` fetches a new version of just-bash.

`src/art/doom.py` builds the cloaked figure in the castle rooms in Blender: a mask, armour, and cloth that really falls over his shoulders. `src/art/make.sh doom` renders him from all sides
and the opening film, `src/art/make.sh finish` puts him into the castle's rooms. The empty rooms (`src/art/out/places/`) are not in the repository: they are
painted by an image generator and only their finished versions are kept, in `docs/art/`. `docs/worlds.js` draws the turning planets on the front page.

The real cases are drawn by `src/cases/`: their words and pictures are in `src/cases/stories.py`, and `python3 src/cases/stories.py` passes the words on to the voice.

To change another film, edit its words in `src/films/lines.json` or its scene in `src/films/*.js`, then run `src/films/make.sh voice Kitchen`
and `src/films/make.sh Kitchen`. The top of `make.sh` says what it needs.

The words, films and exercises are original. **The pictures of Doom on the front page are not ours and not free to reuse:** `docs/art/doom*.webp`, `docs/icon*.png`,
`story-doom.webp`, `close.webp`, `glass.webp`, `pane.webp`, `opening-*.mp4` and `docs/card.jpg` come from posters of Avengers: Doomsday, © Marvel Studios, some possibly fan edits.
These are free study notes by students, not affiliated with or endorsed by Marvel, Disney or Google. If anyone with the rights asks, the pictures come down
(`src/art/film_doom.sh` says how). Planet maps: Solar System Scope, CC BY 4.0, based on NASA data. Opening sound: Holst, Mars, United States Air Force Band,
and thunder by stephan (pdsounds.org), both public domain. The photos of the real cases come from Wikimedia Commons; author and
licence are in `src/photos/photos.json` and at the foot of each page, and films that show them may be shared under CC BY-SA 4.0. The linked
videos belong to their makers and play from YouTube. Sources are at the foot of each page. For learning only. The voice is a computer's: [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), Apache 2.0. The typefaces Cinzel, Google Sans, Atkinson Hyperlegible and Barlow are under the Open Font License.
