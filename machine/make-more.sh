#!/usr/bin/env bash
# Build-time: ~/session/15 to 17: codes, files that talk, detective work. Same style as make-session.sh: folders a, b, ...
# with try.txt. Same bytes in every build. All people and places are made up.
set -euo pipefail
S=/opt/home/session
go() { mkdir -p "$S/$1" && cd "$S/$1"; }
tasks() { cat > try.txt; }

# ------------------------------------------------------------ 15 codes
go 15-codes/a
echo "The library opens at seven" | base64 > one.txt
printf 'Bring your umbrella' | xxd -p > two.txt
printf 'Tea' | xxd -b -c1 | cut -d' ' -f2 > three.txt
echo "Meet at the old jumper stall" | tr 'A-Za-z' 'N-ZA-Mn-za-m' > four.txt
tasks <<'T'
Four notes in four spellings. None of them has a key, so everybody may read them.
1. cat one.txt     capitals, small letters, digits: base64.   base64 -d one.txt
2. cat two.txt     only 0-9 and a-f: hex.   xxd -r -p two.txt ; echo
3. cat three.txt   only 0 and 1. Eight places are worth 128 64 32 16 8 4 2 1: add up the ones.
     printf "\\$(printf %o $((2#01010100)))\n"   lets the machine add up the first one.
4. cat four.txt    looks like words, but shifted. Half an alphabet:   tr 'A-Za-z' 'N-ZA-Mn-za-m' < four.txt
5. Make your own: echo "hello" | base64   and give it to a friend.
T
go 15-codes/b
echo "the parcel is under the third bench" | tr 'a-z' 'h-za-g' > caesar.txt
tasks <<'T'
caesar.txt is a Caesar code. The shift is not known.
1. cat caesar.txt
2. Try one shift:   tr 'd-za-c' 'a-z' < caesar.txt     (that undoes a shift of 3)
3. Try all of them. bash can count for you:
     abc=abcdefghijklmnopqrstuvwxyz
     for k in $(seq 1 25); do echo "$k $(tr "${abc:k}${abc:0:k}" "$abc" < caesar.txt)"; done
   Only one line is English. Its number was the key.
4. Which letter comes most often in caesar.txt?   grep -o '[a-z]' caesar.txt | sort | uniq -c | sort -n | tail -3
   In English that is usually e. How far is it from e to your letter?
T
go 15-codes/c
{ for w in kite river monsoon kite lantern; do printf %s "$w" | md5sum | cut -d' ' -f1; done; } > h.tmp
paste -d' ' <(printf '%s\n' asha ravi meera kabir zoya) h.tmp > stolen-list.txt; rm h.tmp
printf "%s\n" apple butter cricket dragon kite lantern mango monsoon pepper river samosa tiger > words.txt
tasks <<'T'
A made-up website lost its password list. It kept hashes, but without salt.
1. echo -n kite | md5sum     and   echo -n Kite | md5sum     One letter changed: compare them.
2. cat stolen-list.txt       Two people have the same hash. What does that tell you?
3. Nobody can turn a hash back. But you can hash guesses and compare:
     while read w; do echo "$(echo -n "$w" | md5sum | cut -d' ' -f1) $w"; done < words.txt > guesses.txt
     grep "$(grep asha stolen-list.txt | cut -d' ' -f2)" guesses.txt
4. All five in one go:   while read who h; do echo "$who: $(grep "$h" guesses.txt | cut -d' ' -f2)"; done < stolen-list.txt
5. Now with salt:   echo -n "x7Qp-kite" | md5sum   and   echo -n "m2Zt-kite" | md5sum    Same password, two hashes.
Only ever do this with lists that are yours, or made up like this one.
T
go 15-codes/d
cat > xor.py <<'P'
#!/usr/bin/env python3
"""xor.py FILE FILE: mixes two files byte by byte and prints the result. Unreadable bytes are shown as dots."""
import sys
a, b = (open(f, "rb").read() for f in sys.argv[1:3])
print("".join(chr(x ^ y) if 32 <= x ^ y < 127 else "." for x, y in zip(a, b)))
P
python3 - <<'P'
import random
r = random.Random(77)
one, two = b"the boat leaves at nine tonight", b"bring the map and the red scarf"
assert len(one) == len(two)
key = bytes(r.randrange(256) for _ in one)
mix = lambda a, b: bytes(x ^ y for x, y in zip(a, b))
open("key.bin", "wb").write(key)
open("first.bin", "wb").write(mix(one, key))
open("second.bin", "wb").write(mix(two, key))
open("guess.txt", "wb").write(one)
P
tasks <<'T'
Two messages, locked with the same random key.
1. xxd first.bin       noise.
2. python3 xor.py first.bin key.bin      XOR with the key opens it. XOR twice brings you back.
3. Pretend you have no key. Mix the two locked messages with each other:
     python3 xor.py first.bin second.bin     The key is gone! What is left is message one mixed with message two.
4. You guess the first message (guess.txt). Then the second one falls out:
     xor() { python3 -c 'import sys;a,b,c=(open(f,"rb").read() for f in sys.argv[1:]);print(bytes(x^y^z for x,y,z in zip(a,b,c)).decode())' "$@"; }
     xor first.bin second.bin guess.txt
That is why a one-time pad is called one-time.
T

# ------------------------------------------------------------ 16 files that talk
go 16-files-that-talk/a
cp /opt/postcard.png holiday.txt
echo "Only words in here." > sunset.jpg
echo "I was folded small." | gzip -n > poem.mp3
cp /bin/true invoice.pdf
printf '%%PDF-1.4\n%% a very small one\n' > song.doc
tasks <<'T'
Five files, five wrong names.
1. file *      what is each one really?
2. How does it know? Look at the first bytes yourself:   xxd holiday.txt | head -1     89 50 4e 47 = .PNG
3. for f in *; do echo "$f: $(head -c4 "$f" | xxd -p)"; done     the first four bytes of all of them
     89504e47 PNG    ffd8ff JPEG    25504446 PDF    504b0304 ZIP and Word    1f8b gzip    7f454c46 Linux program
4. zcat < poem.mp3
T
go 16-files-that-talk/b
{ cat /opt/postcard.png; printf '\nThis line was glued on after the end of the picture.\n'; } > postcard.png
{ head -c 6000 /bin/true; printf '\0usage: kettle [--milk] [--sugar=N]\0error: out of ginger\0note to myself: the spare key is under the blue pot\0'; tail -c 6000 /bin/true; } > kettle.bin
seq -f 'shelf %g  ok' 1 80 > monday.txt; sed -e '42s/ok/one book missing/' monday.txt > tuesday.txt
tasks <<'T'
1. strings kettle.bin | less      every run of four or more readable letters. Find the note.
2. strings kettle.bin | grep key
3. tail -c 60 postcard.png ; echo      a picture still opens when something is glued behind its end.
4. diff monday.txt tuesday.txt     only the lines that changed: < is the first file, > the second.
T
go 16-files-that-talk/c
printf '%s\n' '14:02  side door opened' '14:06  bell rang' '14:19  side door opened' '14:31  lights off' > library-clock.txt
printf '%s\n' '14:11  bell rang' '14:20  bicycle leaves' '14:26  bicycle comes back' > gate-clock.txt
tasks <<'T'
Two machines wrote down one afternoon. Their clocks do not agree.
1. cat library-clock.txt gate-clock.txt
2. Both heard the same bell. The library says 14:06, the gate says 14:11. So the library's clock shows 5 minutes less than the gate's.
3. Somebody opened the side door at 14:19 on the library's clock. What did the gate's clock show?   date -d '14:19 5 minutes' +%H:%M
4. Was the bicycle inside or outside at that moment?
T

# ------------------------------------------------------------ 17 detective work
go 17-detective/a
cp /opt/postcard.jpg holiday.jpg
exiftool -q -overwrite_original -Make=Lantern -Model="Pocket 3" -DateTimeOriginal="2025:03:14 18:42:10" \
  -GPSLatitude=18.9220 -GPSLatitudeRef=N -GPSLongitude=72.8347 -GPSLongitudeRef=E holiday.jpg
cp holiday.jpg sent-by-chat.jpg; exiftool -q -overwrite_original -all= sent-by-chat.jpg
tasks <<'T'
A phone writes notes into every photo. They are called EXIF.
1. exiftool holiday.jpg      camera, date, and the place.
2. exiftool -n -GPSLatitude -GPSLongitude holiday.jpg      the place as two plain numbers.
3. Paste both numbers, with a comma between them, into any map on the internet. Which famous monument is it?
4. exiftool sent-by-chat.jpg      a chat app threw the notes away. Most of them do.
5. Clean a photo of your own before you post it:   exiftool -all= photo.jpg
T
go 17-detective/b
tasks <<'T'
One moment, many clocks. TZ= tells date which city's clock to use.
1. date -u      UTC, the clock everybody compares with.
2. for c in Asia/Kolkata Asia/Tokyo Asia/Dubai Europe/London America/New_York; do echo "$c $(TZ=$c date +%H:%M)"; done
3. A post says "good morning" and your phone shows 04:30 in India. Which cities have breakfast now?
     for c in Asia/Tokyo Asia/Dubai Europe/London America/New_York America/Los_Angeles; do echo "$c $(TZ=$c date -d 'TZ="Asia/Kolkata" 2025-01-15 04:30' +%H:%M)"; done
T
go 17-detective/c
cat > posts.csv <<'T'
who,day,time
paperboat,monday,16:10
quietfox,monday,16:25
teacup77,monday,18:00
paperboat,tuesday,12:05
quietfox,tuesday,19:30
teacup77,tuesday,14:20
mosscat,tuesday,20:15
mosscat,wednesday,09:12
quietfox,wednesday,21:00
T
cat > stage.txt <<'T'
The singer was on stage, without a phone:
monday     16:00 to 17:00
tuesday    12:00 to 13:00
wednesday  09:00 to 10:00
T
tasks <<'T'
A singer writes under a false name. Four accounts are possible. Nobody can sing and type at the same time.
1. cat stage.txt posts.csv
2. grep monday,16 posts.csv      who wrote during monday's show? Cross them out.
3. Do the same for tuesday and wednesday. Who is left?
4. In one go:   grep -vE 'x' names.txt works like crossing out. Try:
     cut -d, -f1 posts.csv | tail -n +2 | sort -u | grep -vE "$(grep -E 'monday,16|tuesday,12|wednesday,09' posts.csv | cut -d, -f1 | paste -sd'|')"
Nobody left? Then one of your facts is wrong. Very often it is the clock.
T
