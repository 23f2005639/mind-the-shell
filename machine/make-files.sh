#!/usr/bin/env bash
# Build-time: the ready-made files the machine starts with, in /opt/home.
set -euo pipefail
RANDOM=1991   # same files in every build
h=/opt/home
mkdir -p "$h"/{college,downloads,library,hunt/canteen}

cat > "$h/welcome.txt" <<'T'
Welcome! You just opened a file on a Linux machine.
This whole machine is yours. Nobody else is using it.
T

# college: ls, cd, cat, hidden files, grep, pipes
cat > "$h/college/timetable.txt" <<'T'
Monday     09:00  Maths
Monday     11:00  Programming
Tuesday    09:00  Physics
Wednesday  10:00  Programming
Thursday   14:00  Lab
Friday     09:00  Maths
Friday     16:00  Free!
T
echo "Surprise party for the professor. Friday, 16:00, canteen. Tell nobody." > "$h/college/.secret.txt"
first=(Aarav Ananya Arjun Diya Farhan Ishaan Kavya Meera Neha Nikhil Priya Rahul Riya Rohan Sana Tara Vikram Zoya)
branch=(CSE CSE ECE MECH CIVIL)
echo "roll,name,branch,marks,result" > "$h/college/results.csv"
for i in $(seq -w 1 500); do
  m=$((RANDOM % 81 + 20)); r=PASS; [ "$m" -lt 35 ] && r=FAIL
  echo "R$i,${first[RANDOM % 18]},${branch[RANDOM % 5]},$m,$r" >> "$h/college/results.csv"
done

# downloads: names that lie
echo "I am not a photo. I am text with a photo's name." > "$h/downloads/photo.jpg"
cp /bin/true "$h/downloads/song.mp3"
echo "I was squeezed with gzip, then renamed. zcat can read me." | gzip -n > "$h/downloads/notes.txt"

# library: 300 files in folders, for find
for i in $(seq 1 300); do
  d="$h/library/shelf-$((RANDOM % 20 + 1))"; mkdir -p "$d"; echo "Book number $i" > "$d/book-$i.txt"
done
echo "In 1991 a student in Helsinki started a hobby project." > "$h/library/shelf-7/linux-story.txt"

# hunt: the missing samosa
cat > "$h/hunt/start-here.txt" <<'T'
Somebody stole the last samosa from the canteen.
The thief left a note in this folder, but a plain ls won't show it.
T
cat > "$h/hunt/.note.txt" <<'T'
Ha! My next clue is in a file called samosa.txt.
It is somewhere inside the canteen folder. There are 200 files. Enjoy.
T
for i in $(seq 1 200); do
  d="$h/hunt/canteen/shelf-$((RANDOM % 15 + 1))/box-$((RANDOM % 4 + 1))"; mkdir -p "$d"; echo "Just a plate." > "$d/plate-$i.txt"
done
mkdir -p "$h/hunt/canteen/shelf-9/box-3"
echo "Too slow! The guard saw me. Search register.txt for the word midnight." > "$h/hunt/canteen/shelf-9/box-3/samosa.txt"
{ for _ in $(seq 1 900); do printf '%02d:%02d  nobody came\n' $((RANDOM % 24)) $((RANDOM % 60)); done
  echo "00:00  midnight: someone dropped cctv.jpg and ran. It is not really a photo."
  for _ in $(seq 1 400); do printf '%02d:%02d  nobody came\n' $((RANDOM % 24)) $((RANDOM % 60)); done; } > "$h/hunt/register.txt"
cat > "$h/hunt/cctv.jpg" <<'T'
You got me. My name is in name.txt, written in base64.
That is not a secret code, just another way to write text. Undo it with:
    base64 -d name.txt
T
echo "It was me, the cook. I was hungry too." | base64 > "$h/hunt/name.txt"

cat > /usr/local/bin/reset-files <<'SH'
#!/bin/sh
cd ~ && chmod -R u+rwX session 2> /dev/null; rm -rf college downloads library hunt session welcome.txt && cp -r --preserve=timestamps /opt/home/. . && bash /opt/session/start && echo "All files are back to how they started."
SH
chmod 755 /usr/local/bin/reset-files

cat > /etc/motd <<'T'

  You're in. This is a real Linux machine, and it is all yours.
  Start with:  ls          Made a mess?  reset-files          Leave:  exit
  The practice website is at http://localhost:8080 in your own browser.

T
rm -f /etc/update-motd.d/*
# places any user may write to by default; students get only their home and /tmp, which are size-limited
chmod 755 /var/tmp /run/lock
