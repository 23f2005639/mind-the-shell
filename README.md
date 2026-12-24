# Mind the Shell

Notes for people who have never opened a terminal: Linux, codes, files, websites and detective work, told from zero, with
true stories, 31 short films, small tools that run in the browser, and a practice machine of your own.

**Read the notes: https://23f2005639.github.io/mind-the-shell/**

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
| `src/` | the notes (`pages/`), the films (`films/`), the Null King's city (`art/`, made in Blender), the case photos with their credits (`photos/`) and the builder |

To change a page, edit `src/pages/*.md`, then:

```sh
uv run --with markdown src/build.py              # builds docs/, and stops at a broken link
./start.sh fresh && python3 src/check.py         # types every command of the notes into the machine and compares the answers
docker exec mind-the-shell python3 /srv/canteen/app.py --test
```

The words, drawings, films, exercises and the Null King are original. The photos of the real cases come from Wikimedia Commons; author and
licence are in `src/photos/photos.json` and at the foot of each page, and films that show them may be shared under CC BY-SA 4.0. The linked
videos belong to their makers and play from YouTube. Sources are at the foot of each page. For learning only. The typefaces Barlow and Atkinson Hyperlegible are under the Open Font License.
