#!/usr/bin/env bash
# Build-time: ~/session, the playground for the notes. One folder per command
# taught, each in two versions, a and b, with try.txt: small tasks to type along with.
# Same bytes in every build (RANDOM is seeded). All people and places are made up.
set -euo pipefail
RANDOM=2312
S=/opt/home/session
go() { mkdir -p "$S/$1" && cd "$S/$1"; }
tasks() { cat > try.txt; }   # try.txt of the folder we are in

mkdir -p "$S"
cat > "$S/README.txt" <<'T'
Your playground for the notes. Break anything here: reset-files puts it all back.
Every folder has two versions, a and b. Each has try.txt with small tasks: cat try.txt

  01-moving         pwd  ls  cd  ..  ~  /
  02-listing        ls -l -a -t -r -S   and   $( )
  03-reading        cat  cat -n  cat -v
  04-long-files     head  tail  wc -l  less
  05-making         mkdir  echo >  >>  cp  mv  rm
  06-hidden-lying   ls -a  file
  07-find           find -name -iname -type
  08-grep           grep -c -n -i -v -l -o -r
  09-pipes          |  cut  sort  uniq -c  head
  10-one-line       sed -n 5p  head | tail  grep -o  cut -c
  11-rights         ls -l  stat -c %a  chmod  printf
  12-which-links    type -a  PATH  ln -s  readlink -f
  13-programs       ps  pgrep  kill -N
  14-proc           /proc/PID: cmdline  environ  fd   and   tr
  15-codes          base64  xxd  tr  md5sum  sha256sum  xor.py
  16-files-that-talk   file  xxd  strings  diff  and two clocks that disagree
  17-detective      exiftool  TZ=... date   and crossing out suspects
T

# ------------------------------------------------------------ 01 moving: pwd ls cd
go 01-moving/a
mkdir -p campus/{library/{ground-floor,first-floor/{reading-room,computer-lab}},canteen/kitchen,hostel/{block-a,block-b/room-{101..104}}}
echo "You found the computer lab. Type pwd to see the whole way here." > campus/library/first-floor/computer-lab/sign.txt
echo "Room 103. Somebody left a note: the canteen kitchen has fresh samosas." > campus/hostel/block-b/room-103/note.txt
echo "Fresh samosas! Now go home in one step: cd ~" > campus/canteen/kitchen/tray.txt
tasks <<'T'
1. ls, then cd campus, then ls again. What is inside?
2. Walk to library/first-floor/computer-lab one folder at a time (cd library, cd first-floor, ...). Then: pwd
3. Go back up two folders with cd ../..   then pwd. Where are you?
4. From here, read campus/hostel/block-b/room-103/note.txt without walking there: cat with the whole path.
5. Follow the note. Then cd ~ and pwd: home.
Tip: press Tab after the first letters of a name. The shell finishes it for you.
T
go 01-moving/b
mkdir -p metro/{red-line/{station-1,station-2,station-3/exit-a,station-3/exit-b},blue-line/{station-1,station-2/platform-2},interchange}
echo "Wrong exit. Try exit-b." > metro/red-line/station-3/exit-a/board.txt
echo "Exit B. Take the blue line to station-2, platform 2." > metro/red-line/station-3/exit-b/board.txt
echo "You made it. The train home leaves from /  (the very top). Try: cd / then ls, then cd ~ to come back." > metro/blue-line/station-2/platform-2/board.txt
tasks <<'T'
1. cd metro/red-line/station-3 and look around with ls. Read the boards: cat exit-a/board.txt
2. Go where the boards say, using .. to go up: cd ../../blue-line/...
3. pwd at every stop. The path grows and shrinks as you move.
4. cd /  then ls: the top of the whole machine. cd ~ brings you home. cd - goes back to where you just were.
T

# ------------------------------------------------------------ 02 listing: ls -l -a -t -r -S, $( )
go 02-listing/a
days=(monday tuesday wednesday thursday friday saturday sunday)
lines=("Monday: I found a strange key in the library." "Tuesday: The key opens nothing on the ground floor."
       "Wednesday: A door on the first floor has the same shape." "Thursday: The door opens into an old store room."
       "Friday: Inside, a box of letters from 1991." "Saturday: The letters are about a student's hobby project."
       "Sunday: It was Linux. I am keeping the key.")
order=(3 6 0 5 1 4 2)   # names mixed up on purpose: only the times are in order
for i in "${!order[@]}"; do d=${order[i]}; echo "${lines[d]}" > "page-${days[i]}.txt"; touch -d "@$((1735700000 + d * 86400))" "page-${days[i]}.txt"; done
tasks <<'T'
A diary in seven pages. The page names are mixed up, but every page kept the time it was written.
1. ls     then  ls -l     The -l shows size, owner and time.
2. ls -lt   newest first.   ls -ltr   oldest first (-r turns any list around).
3. Read the pages in the order they were written, all at once:   cat $(ls -tr page-*)
   $( ) runs the command inside first and puts its answer there. Here: the page names, oldest first.
4. What happened on the last day?
T
go 02-listing/b
for f in movie.mp4:900000 song.mp3:70000 photo.jpg:300000 notes.txt:2000 game.zip:500000 cv.pdf:40000; do
  head -c "${f#*:}" /dev/zero > "${f%:*}"; touch -d "@$((1735000000 + RANDOM * 60))" "${f%:*}"; done
echo "You looked at the hidden ones too." > .hidden-receipt.txt
tasks <<'T'
1. ls -l    then  ls -lS   biggest first.   ls -lSr   smallest first.
2. ls -lh   sizes people can read (K, M).
3. ls -la   everything, also the hidden file that starts with a dot.
4. Which file is newest? ls -lt | head -2
5. Options can go together: ls -lhSr  is the same as  ls -l -h -S -r
T

# ------------------------------------------------------------ 03 reading: cat -n -v
go 03-reading/a
printf 'Chai for the whole lab\r\n\r\nBoil one cup of water\r\nAdd tea and ginger\r\nAdd milk, boil again\r\nThe secret word is: cardamom\r\n' > recipe.txt
printf 'Chai for the whole lab\n\nBoil one cup of water\nAdd tea and ginger\nAdd milk, boil again\nThe secret word is: cardamom\n' > recipe-linux.txt
tasks <<'T'
recipe.txt was written on Windows. Windows ends every line with an invisible \r.
1. cat recipe.txt   It looks normal.
2. cat -n recipe.txt   numbers the lines. Which line is empty?
3. cat -v recipe.txt   shows invisible characters: ^M is the \r.
4. cat -v recipe-linux.txt   No ^M: a Linux file. Same words, different bytes: ls -l shows two different sizes.
T
go 03-reading/b
printf 'Wi-Fi password: rain1991\b\b\b\b\b\b\b\b********\n' > wifi.txt
printf 'Name\tRoom\tPhone\nAnka\t101\t5550101\nMilos\t102\t5550102\n' > contacts.txt
tasks <<'T'
1. cat wifi.txt   Stars only?
2. cat -v wifi.txt   ^H is a backspace: the file wrote the password, went back, and wrote stars over it.
   cat shows what the screen ends up with. cat -v shows what the file really holds.
3. cat -A contacts.txt   even more: ^I is a Tab, $ marks the end of a line.
4. cat -n wifi.txt contacts.txt   cat can read two files in one go, numbering lines across both.
T

# ------------------------------------------------------------ 04 long files: head tail wc less
go 04-long-files/a
{ for i in $(seq 1 2999); do printf '2025-01-%02d %02d:%02d  visitor %d entered the library\n' $((i % 28 + 1)) $((RANDOM % 24)) $((RANDOM % 60)) $((RANDOM % 900 + 100)); done
  echo "2025-01-31 23:59  the librarian locked up and went home"; } > visitors.log
tasks <<'T'
visitors.log has 3000 lines. Too long for cat.
1. head visitors.log   the first 10 lines.   head -n 3 visitors.log   only 3.
2. tail -n 1 visitors.log   the very last line: who went home?
3. wc -l visitors.log   counts the lines.
4. less visitors.log   arrows or Space to move, /librarian then Enter to search, n for the next one, q to quit.
T
go 04-long-files/b
words=(ivory castle river bridge winter bread clock tower market snow lantern goose)
for c in 1 2 3; do { echo "CHAPTER $c"; for i in $(seq 1 400); do echo "${words[RANDOM % 12]} ${words[RANDOM % 12]} ${words[RANDOM % 12]} and ${words[RANDOM % 12]}."; done; echo "END OF CHAPTER $c"; } > "chapter-$c.txt"; done
tasks <<'T'
1. wc -l chapter-*.txt   counts every chapter and adds them up. * means any text.
2. head -n 2 chapter-2.txt   and   tail -n 2 chapter-2.txt
3. tail -n +399 chapter-1.txt   from line 399 to the end.
4. less chapter-3.txt   G jumps to the end, g back to the start, q quits.
T

# ------------------------------------------------------------ 05 making: mkdir echo > >> cp mv rm
go 05-making/a
for f in maths-notes.txt physics-notes.txt selfie.jpg holiday.jpg song.mp3 maths-homework.txt meme.jpg; do echo "just a $f" > "$f"; done
tasks <<'T'
A messy desk. Tidy it.
1. mkdir photos notes    makes two folders.
2. mv *.jpg photos/     moves every .jpg in one go.   ls photos
3. mv maths-* physics-* notes/
4. cp notes/maths-notes.txt notes/maths-notes-copy.txt    then ls notes
5. rm song.mp3    gone for good: there is no bin.
6. echo "tidy" > status.txt   writes a new file.   echo "very tidy" >> status.txt   adds a line.   cat status.txt
7. echo "oops" > status.txt   and cat it again: > wipes the file first. That is how files get lost.
T
go 05-making/b
tasks <<'T'
Plan a party, in an empty folder.
1. mkdir -p party/food party/music   -p makes the folder in between too.
2. echo "samosa" > party/food/list.txt ; echo "chai" >> party/food/list.txt ; cat party/food/list.txt
3. cp -r party party-backup    -r copies a folder with everything inside.
4. mv party/music party/songs    mv also renames.
5. rm -r party-backup    -r deletes a folder and everything in it. Careful.
6. rmdir party/songs    only works on an empty folder: a safe delete.
Made a mess? reset-files puts the whole machine back.
T

# ------------------------------------------------------------ 06 hidden and lying: ls -a, file
go 06-hidden-lying/a
mkdir -p .attic/.chest drawer
echo "A plain sock." > drawer/sock.txt
echo "You found the hidden folder. Inside it, another one is hidden." > .attic/readme.txt
echo "The last hidden file. Names that start with a dot hide from ls, not from you." > .attic/.chest/.gold.txt
tasks <<'T'
1. ls   and then   ls -a   The dot files show up, and . (here) and .. (one up).
2. ls -a .attic   then go deeper. Find .gold.txt and read it.
3. ls -la   shows the hidden ones with their details.
4. Any name can hide: echo hi > .mine ; ls ; ls -a
T
go 06-hidden-lying/b
echo "I am a text file pretending to be a picture." > beach.png
printf '#!/bin/bash\necho "I am a little program with a photo name."\n' > selfie.jpg
echo "Squeezed small with gzip, then given a .txt name." | gzip -n > readme.txt
cp /bin/true calculator.pdf
tasks <<'T'
A file's name is only a label. It can lie.
1. ls   Four files: a picture, a photo, a text, a pdf?
2. file *   file reads the first bytes, the "magic", and says what each one really is.
3. cat beach.png   Fine, it was text.   bash selfie.jpg   runs the "photo".
4. zcat readme.txt   reads a gzip file.
5. Do not cat calculator.pdf: it is a program, and your screen fills with junk. If that happens: reset
T

# ------------------------------------------------------------ 07 find
go 07-find/a
for i in $(seq 1 400); do d="warehouse/aisle-$((RANDOM % 12 + 1))/rack-$((RANDOM % 6 + 1))"; mkdir -p "$d"; echo "box $i" > "$d/box-$i.txt"; done
mkdir -p warehouse/aisle-9/rack-4/top-shelf
echo "The lost parcel. Well found." > warehouse/aisle-9/rack-4/top-shelf/PARCEL-0042.txt
tasks <<'T'
400 boxes in a warehouse, and one lost parcel.
1. find warehouse -name 'box-77.txt'   where is box 77?
2. find warehouse -iname 'parcel*'   -iname ignores capitals. * means anything.
3. find warehouse -type d -name 'top*'   only folders (d). -type f is only files.
4. find warehouse -name '*.txt' | wc -l   how many files in all?
T
go 07-find/b
exts=(jpg jpg jpg png txt mp3)
for i in $(seq 1 150); do printf -v d 'photos/%d/%02d' $((2018 + RANDOM % 7)) $((RANDOM % 12 + 1)); mkdir -p "$d"; echo "picture $i" > "$d/IMG_$((1000 + i)).${exts[RANDOM % 6]}"; done
mkdir -p photos/2021/07 && echo "Found the one from the trip." > photos/2021/07/trip-to-the-hills.jpg
tasks <<'T'
1. find photos -name '*.png'   every png.
2. find photos -name '*.jpg' | wc -l   how many jpg photos?
3. find photos -name '*trip*'   any name with trip in it.
4. find photos/2021 -type f | head   only the files of 2021.
5. find . -empty   finds empty files and folders. Any here?
T

# ------------------------------------------------------------ 08 grep
go 08-grep/a
names=(Anka Milos Greta Tomas Irina Pavel Zora Lenka)
msgs=("anyone in the lab?" "who has the notes" "canteen at 1?" "ok" "the wifi is down again" "LOL" "exam on friday!!" "is the lab open" "bring the charger")
{ for i in $(seq 1 600); do printf '%02d:%02d %s: %s\n' $((RANDOM % 24)) $((RANDOM % 60)) "${names[RANDOM % 8]}" "${msgs[RANDOM % 9]}"; done
  echo "23:58 Zora: the Wi-Fi password changed to samosa2025"; } > chat.log
tasks <<'T'
600 chat messages. grep prints only the lines with your word.
1. grep wifi chat.log | head   and   grep -i wifi chat.log | head   -i ignores capitals (Wi-Fi? try grep -i wi-fi)
2. grep -c Zora chat.log   counts Zora's messages.
3. grep -n password chat.log   the line number too.
4. grep -v ok chat.log | head   -v keeps the lines WITHOUT the word.
5. grep -o 'password changed to [a-z0-9]*' chat.log   -o prints only the part that matched.
T
go 08-grep/b
mkdir -p letters
for i in $(seq 1 60); do echo "Dear friend, letter $i. The weather is fine. Greetings from the hills." > "letters/letter-$i.txt"; done
echo "Dear friend, letter 61. The secret meeting is at the old bridge." > letters/letter-61.txt
echo "Dear friend, letter 62. Do not tell anyone about the secret." > letters/letter-62.txt
mkdir -p letters/old && echo "An old letter. The secret is safe." > letters/old/letter-0.txt
tasks <<'T'
1. grep secret letters/*   which letters say secret?
2. grep -l secret letters/*   -l names only the files.
3. grep -r secret letters   -r looks in folders inside folders too (found letters/old?).
4. grep -rc secret letters | grep -v ':0'   how many times in each file, without the zeros.
T

# ------------------------------------------------------------ 09 pipes: | cut sort uniq
go 09-pipes/a
items=(samosa chai vada-pav dosa chai samosa poha chai maggi)
{ echo "time,student,item,price"; for i in $(seq 1 300); do it=${items[RANDOM % 9]}; printf -v t '%02d:%02d' $((RANDOM % 8 + 9)) $((RANDOM % 60)); echo "$t,${names[RANDOM % 8]},$it,$((RANDOM % 4 * 5 + 10))"; done; } > orders.csv
tasks <<'T'
| sends what one command prints into the next one.
1. head -3 orders.csv   the columns: time,student,item,price
2. cut -d, -f3 orders.csv | head   only the 3rd column. -d, says the columns are split by commas.
3. cut -d, -f3 orders.csv | sort | uniq -c   counts each item (uniq needs sorted input).
4. ... | sort -n   puts those counts in order: what sells most?
5. grep chai orders.csv | wc -l   how many chai orders?
T
go 09-pipes/b
{ echo "player,team,runs"; b=(CSE ECE); for i in $(seq 1 120); do echo "${names[RANDOM % 8]},${b[RANDOM % 2]},$((RANDOM % 100))"; done; } > cricket.csv
tasks <<'T'
1. grep CSE cricket.csv | wc -l   how many innings by CSE?
2. sort -t, -k3 -n cricket.csv | tail -3   the three best scores. -t, columns by commas, -k3 the 3rd, -n as numbers.
3. cut -d, -f1 cricket.csv | sort | uniq -c | sort -n   who played most?
4. Build your own chain: Lenka's best score.
T

# ------------------------------------------------------------ 10 one line: sed -n Np, head|tail, grep -o, cut -c
go 10-one-line/a
{ for i in $(seq 1 600); do echo "brick brick brick brick brick"; done; } > wall.txt
sed -i '317s/.*/brick brick LANTERN brick brick/' wall.txt
echo "Psst. The loose brick is on line number 317 of wall.txt." > note.txt
tasks <<'T'
1. cat note.txt
2. sed -n 317p wall.txt   prints only line 317. (-n: print nothing else, 317p: print line 317)
3. head -n 317 wall.txt | tail -n 1   another way to the same line.
4. Now let the computer read the note too:
     grep -o '[0-9][0-9]*' note.txt                 only the number
     sed -n "$(grep -o '[0-9][0-9]*' note.txt)p" wall.txt
   $( ) puts the number into the command. One line, no copying by hand.
T
go 10-one-line/b
{ for i in $(seq 1 250); do printf 'locker %03d  code %04d-%04d\n' "$i" $((RANDOM % 10000)) $((RANDOM % 10000)); done; } > lockers.txt
echo "My locker? It is number 142. The code is the part after the dash." > note.txt
tasks <<'T'
1. grep -o 'number [0-9]*' note.txt   just the words "number 142".
2. grep -o 'number [0-9]*' note.txt | cut -d' ' -f2   just 142.
3. sed -n 142p lockers.txt   the locker's line.
4. sed -n 142p lockers.txt | cut -c 23-26   characters 23 to 26: the part after the dash.
5. In one line, from the note alone:   sed -n "$(grep -o 'number [0-9]*' note.txt | cut -d' ' -f2)p" lockers.txt
T

# ------------------------------------------------------------ 11 rights: ls -l stat chmod printf
go 11-rights/a
for f in diary.txt timetable.txt game.sh exam-paper.txt shared.txt; do echo "just $f" > "$f"; done   # /opt/session/start sets their rights
chmod 755 game.sh
printf '#!/bin/bash
echo "You gave me the right to run. Thank you."
' > hello.sh
chmod 644 hello.sh
tasks <<'T'
-rw-r--r--: after the first character, three groups of three: owner, group, everyone. r read, w write, x run.
1. ls -l   who may read diary.txt? Who in your group may read shared.txt?
2. stat -c %a *   the same rights as numbers: r=4 w=2 x=1, added per group. rw- = 6, r-- = 4, so 644.
3. ./hello.sh   refused: no x. chmod +x hello.sh   then ./hello.sh again.
4. chmod 600 timetable.txt ; ls -l timetable.txt   now only you can read it.
5. echo more >> exam-paper.txt   refused: 400 means read only, even for you.
T
go 11-rights/b
for i in 1 2 3 4 5; do echo "Piece $i. The clue is in its rights, not in these words." > "piece-$i"; done   # rights set by /opt/session/start
tasks <<'T'
Rights are numbers, and letters are numbers too. These five files spell a word.
1. ls -l   strange rights, like ---xr-xr-x.
2. stat -c '%a %n' piece-*   numbers: 155, 145, ...
3. Every letter has a number. printf '\101\n' prints A: \ and three digits in base 8 make one letter.
     printf '\155\n'    then try the others.
4. All in one go:   for m in $(stat -c %a piece-*); do printf "\\$m"; done; echo
   for repeats the part after do once for every number.
T

# ------------------------------------------------------------ 12 which program, which file: type -a, PATH, ln -s, readlink -f
go 12-which-links/a
mkdir -p signs/one signs/two signs/three
echo "The end of the trail: the treasure is a good night's sleep." > signs/three/treasure.txt
ln -s ../three/treasure.txt signs/two/arrow
ln -s ../two/arrow signs/one/arrow
ln -s signs/one/arrow START
tasks <<'T'
A link is a signpost to another file. Signposts can point to signposts.
1. ls -l   START -> signs/one/arrow   the arrow shows where it points.
2. cat START   cat follows every sign and reads the end.
3. readlink START   one step only.   readlink -f START   the whole way, to the real file.
4. ln -s signs/three/treasure.txt shortcut ; ls -l shortcut ; rm shortcut   make your own.
T
go 12-which-links/b
mkdir -p /opt/session/tricks
printf '#!/bin/sh\necho "This is not the real ls. It is a fake one in /opt/session/tricks."\n' > /opt/session/tricks/ls
printf '#!/bin/sh\necho "Fake date: it is always 1991 here."\n' > /opt/session/tricks/date
chmod 755 /opt/session/tricks/*
tasks <<'T'
Two programs can have the same name. The shell runs the first one it finds on its list, PATH.
1. echo $PATH   the folders it searches, in order, split by :
2. type -a ls   every ls it knows. Right now just the real one.
3. PATH=/opt/session/tricks:$PATH   puts a folder of fakes first (for this window only).
4. ls   and   date   now the fakes answer. type -a ls   shows both, the fake first.
5. /usr/bin/ls   the full address always gets the real one.   /bin/date   too.
6. Close the window, or: PATH=${PATH#*:}   and all is normal again.
T

# ------------------------------------------------------------ 13 programs: ps pgrep kill
go 13-programs/a
tasks <<'T'
A radio runs on your machine. It listens for one signal only: number 10.
1. ps -ef | grep session-radio   find it, and its PID (the 2nd column).
2. pgrep -f session-radio   gives only the PID.   pgrep -lf session   all with session in the name.
3. kill -15 PID   (your PID): the radio writes in radio.log that it did not listen. cat radio.log
4. kill -10 PID   now the right signal: cat heard.txt
5. One line, no copying:   kill -10 $(pgrep -f session-radio)
kill -l lists every signal: 9 KILL, 10 USR1, 15 TERM ...
T
go 13-programs/b
tasks <<'T'
A stubborn program, session-stubborn, ignores the polite stop.
1. pgrep -f session-stubborn   its PID.
2. kill PID   (no number means 15, "please stop")   then pgrep again: still there.
3. kill -9 PID   9 cannot be ignored.   pgrep again: gone.
4. sleep 500 &   start your own program in the background. jobs, then kill %1.
reset-files starts the radio and the stubborn one again.
T

# ------------------------------------------------------------ 14 /proc: cmdline environ fd, tr
go 14-proc/a
tasks <<'T'
/proc has a folder for every running program, named by its PID.
1. pgrep -f session-courier   its PID.
2. ls /proc/PID   (your PID)
3. cat /proc/PID/cmdline ; echo   how it was started. The parts are glued with invisible zeros.
4. cat /proc/PID/environ | tr '\0' '\n'   its settings, one per line: tr swaps every zero for a new line.
   Where is the courier going, and what does it carry?
5. tr swaps any characters: echo rain | tr a-z A-Z
T
go 14-proc/b
tasks <<'T'
session-keeper opened a file, then the file was deleted. It is gone from every folder, but the keeper still holds it open.
1. pgrep -f session-keeper
2. ls -l /proc/PID/fd   fd = the files a program holds open. One says (deleted).
3. cat /proc/PID/fd/5   read it anyway.
4. ls -l /proc/$$/fd   $$ is your own shell. 0, 1 and 2 are your keyboard and screen.
T

# the programs of 13 and 14: started as the student at boot and by reset-files (they live outside ~ so a reset can't break them)
mkdir -p /opt/session
cat > /opt/session/radio.sh <<'T'
d=/home/student/session/13-programs/a
trap 'echo "That was not signal 10. The radio ignores it and keeps listening." >> $d/radio.log' HUP INT TERM
trap 'echo "Signal 10 heard. The message: the old mill, at noon. Bring chai." > $d/heard.txt' USR1
while :; do sleep 60 & wait $!; kill $! 2> /dev/null; done
T
cat > /opt/session/start <<'T'
#!/bin/bash
# Starts the running programs of ~/session (13-programs, 14-proc) as the student, unless they already run.
cd /home/student/session 2> /dev/null || exit 0
running() { pgrep -u "$(id -u)" -f "^$1" > /dev/null; }
detach() { setsid -f "$@" < /dev/null > /dev/null 2>&1; }
# rights a student's copy can't take from root's files (owner-only ones aren't readable to copy): set them here
chmod 600 11-rights/a/diary.txt; chmod 400 11-rights/a/exam-paper.txt; chmod 640 11-rights/a/shared.txt 2> /dev/null
i=0; for m in 155 145 144 151 141; do i=$((i + 1)); chmod "$m" "11-rights/b/piece-$i" 2> /dev/null; done
running session-radio || detach env -i bash -c 'exec -a session-radio bash /opt/session/radio.sh'
running session-stubborn || detach env -i bash -c 'trap "" HUP INT TERM; exec -a session-stubborn sleep infinity'
running session-courier || detach env -i HOME=/home/student GOING_TO=the-hill-station CARRIES=two-kilos-of-cheese DRIVER=Pavel \
  bash -c 'exec -a session-courier sleep infinity'
running session-keeper || { echo "A deleted file, still open. Whoever holds a file can read it, deleted or not." > 14-proc/b/kept.txt &&
  detach env -i bash -c 'exec 5< 14-proc/b/kept.txt; rm 14-proc/b/kept.txt; exec -a session-keeper sleep infinity'; }
T
chmod 755 /opt/session/start
