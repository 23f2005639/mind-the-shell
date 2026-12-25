title: Linux
first: whoami
lede: You need to know nothing. Not what Linux is, not what a shell is, not why anybody would type at a black window when there is a mouse. We start with the computer itself, slowly, and only then touch the first command.

# computer | What is a computer, really?
Forget the screen and the keyboard for a moment. Inside, a computer is a helper who is **incredibly fast and has no idea what anything means**. It can do three things: remember, calculate, and carry something from one place to another. That's all. Every game, every film, every chat is made of those three, billions of times a second.

Think of a cook in a kitchen:

{{film Kitchen}}

| In the kitchen | In the computer | What to know |
|---|---|---|
| the cupboard | the **disk** (storage, 512 GB) | big and slow. Things stay there when the power is off |
| the worktop | the **memory** (RAM, 16 GB) | small and quick. Wiped clean when the power goes |
| the cook | the **processor** (CPU) | does one small step after another, very fast |
| the recipe | a **program** | a list of steps, written by a person |

When you open an app, its recipe is carried from the cupboard to the worktop, and the cook starts reading. When your laptop is slow with forty tabs open, the worktop is full.

And a **file**? Anything with a name in the cupboard. A photo, a song, an essay, and also every program.

{{ask You typed for an hour, didn't save, and the power went out. Where was your text? | On the worktop, in memory. *Save* means: carry it to the cupboard.}}

# system | Who is in charge?
Twenty programs run at once and all of them want the cook, the worktop and the cupboard. Somebody has to say who goes first, and to stop one program from eating another one's lunch.

That somebody is the **operating system**. It's the first program that starts and the last one that stops, and it's the only one allowed to touch the hardware. Everybody else has to ask.

{{film Caretaker}}

You already know a few: **Windows** on most laptops, **macOS** on Macs, **iOS** on iPhones, **Android** on most other phones. And **Linux**, on nearly everything you don't see.

{{ask Why can a game crash without taking the whole computer with it? | The operating system keeps every program in its own room. If one falls over, the caretaker cleans up that room, and the others don't notice.}}

# linux | So what is Linux?
Linux is an operating system that belongs to everybody. You may use it, read how it works, change it and give it away, and you pay nothing.

{{case linus | A student's hobby}}
In 1991 Linus Torvalds was 21 and studying in Helsinki. He wanted a system like the big one at his university, but that kind cost far more than a student had. So he began writing his own. In August he told a newsgroup about it and called it *just a hobby*. Then he did the thing that changed everything: he put it on the internet, with all its source text, and let strangers improve it.

{{film Hobby}}

Not everybody was impressed. In January 1992 Andrew Tanenbaum, the professor whose small teaching system Minix had taught Linus how such things work, wrote in public that Linux was *obsolete*. They argued, and the work went on. The same year Linus put Linux under the licence that Richard Stallman had written for his GNU project. It promises that everybody may use, read and change the program, and that it stays that way. Even the name came from somebody else: Linus wanted *Freax*. Ari Lemmke, who ran the server, called the folder *linux*.

The hobby now runs the phones in most pockets, because Android is built on it. It runs all of the 500 fastest supercomputers on Earth. And in 2021 it flew: NASA's little helicopter Ingenuity, the first aircraft to fly under its own power on another planet, had Linux on board. Five flights were planned. It made 72, the last one in January 2024. Linus Torvalds still looks after the heart of Linux today.

{{photo mars | Ingenuity on Mars, on the 46th Martian day of its mission}}
{{end}}

**Ubuntu**, **Fedora**, **Kali**? All Linux. The core is the same, and each comes packed with different programs, like one engine in many cars. Such a package is called a *distribution*. Your practice machine is an Ubuntu.

{{ask Your friend says "nobody uses Linux". What do you say? | "You used it on the way here." An Android phone, most websites it opened, and the computers behind them.}}

# server | Machines, servers and boxes
In class you'll hear "log in to your machine", and wonder where it is. **Machine** is just another word for computer. Any computer.

A **server** is a computer with one job: it waits until somebody asks, and answers. When you open a website, your phone asks a server. It isn't a special kind of magic. An old laptop can be one. The big ones stand in halls, thousands in a row, without a screen, a keyboard or a mouse.

And now you know why people still type. **How would you click on a computer that has no screen, in another country?** You send it words, and it sends words back. Words are tiny, they work over the worst connection, and you can write them down and use them again tomorrow.

One more trick: one strong computer can pretend to be many small ones. Each pretend computer has its own files and its own users, and believes it is alone.

- A **virtual machine** pretends to be a complete computer, with its own operating system.
- A **container** is lighter. It shares the core of the system and gets its own closed room. Your practice machine is one, a small Linux living inside your laptop.

You can fill it with rubbish, delete everything and break it for good. Outside the box, your laptop doesn't notice.

{{ask Where is your practice machine when you're at home? | If you followed [the setup](setup.html), inside your own laptop. If your teacher gave you an address, inside a computer somewhere else. It looks and feels the same, and that's the point.}}

# terminal | The black window
With a mouse you *point* at what the programmer drew for you. With words you *say* what you want, also things nobody drew a button for.

Suppose you have 3,000 photos and want only those from March, renamed, in a new folder. With the mouse: an afternoon. With words: one line.

Two names get mixed up all the time, so let's settle them:

- The **terminal** is the window. It shows letters and passes on your keys. Like a telephone.
- The **shell** is the program that listens at the other end, understands your line, and gets things done. Like the person who picks up. Yours is called **bash**.

What you see when it's your turn is the **prompt**:

```text
student@practice:~$
```

| | |
|---|---|
| `student` | who you are |
| `practice` | which machine you are on |
| `~` | where you stand. `~` means your home folder |
| `$` | your turn. Type something |

It isn't angry with you, it's waiting. If you type nonsense it says "command not found", and then it waits again. **You can't break a computer by typing a wrong word.**

{{ask Why is it called a shell? | Because it's the outer layer: you touch the shell, and the core of the system, the *kernel*, sits inside. Like a nut.}}

# enter | Your first words
Open the terminal: press **Try it** in the box below. It's a small Linux inside this page, there is nothing to install and nothing you can break. (The [practice machine](setup.html) is a bigger one that you install on a laptop. You need it only for the Web part, and for the few boxes that say so.) Type each line, press Enter, and read the answer before the next. Slowly is fine.

```run .
$ whoami
student
$ echo hello
hello
$ hostname
practice
$ pwd
/home/student
```

Four questions, four answers. Who am I? Say hello. Which machine is this? Which folder am I in (*print working directory*)?

Now a longer sentence. Nearly every command is built like this one:

| `ls` | `-l` | `college` |
|---|---|---|
| **what** to do | **how** | **on what** |
| the command: list | an option, with a dash: the long way | an argument: this folder |

```run .
$ ls college
results.csv
timetable.txt
$ ls -l college
…
```

So what happens in the blink between Enter and the answer? Four stops:

{{film Enter}}

The shell cuts your line at the spaces, and that explains most beginners' errors:

- `cd..` fails: one word, and nobody has that name. `cd ..` is two.
- `Ls` fails: capitals count.
- `cat my notes.txt` asks for two files, *my* and *notes.txt*. Put quotes around it: `cat 'my notes.txt'`.

Three keys that make life better: **Tab** finishes a name for you, **arrow up** brings back your last line, and `Ctrl`+`C` stops whatever is running.

Forgot how something works? `man ls` opens the manual, and `q` gets you out again. Everybody forgets. Nobody knows all this by heart.

{{ask In `head -3 poem.txt`, which part is what? | `head` is the command: show the beginning. `-3` is the option: three lines. `poem.txt` is the argument: from this file.}}

{{yt I4EWvMFj37g | The fast tour, when you've done the slow one}}

# tree | Where am I?
On Windows you know `C:`. Linux has nothing like that. There is **one tree of folders**, upside down, and its top is called `/`. Every file on the machine hangs somewhere below it.

You always *stand* in one of these folders. It's like a building: "open the door on the left" means something different on each floor. When Linux says "No such file", it usually exists. You're just on the wrong floor.

{{film Tree}}

Three commands are enough to walk anywhere:

| Type | It means |
|---|---|
| `pwd` | where am I? |
| `ls` | what is here? |
| `cd photos` | go into photos |
| `cd ..` | go up one floor |
| `cd` | take me home |

There are two ways to say where something is, like in real life:

- **From the top:** `/home/student/college/timetable.txt`. Starts with `/`. Works wherever you stand, like a full postal address.
- **From here:** `college/timetable.txt`. No `/` in front. Like "second door on the left".

```run 01-moving/a
$ ls
campus
try.txt
$ cd campus/library/first-floor/computer-lab
$ cat sign.txt
You found the computer lab. Type pwd to see the whole way here.
$ cd ../..
$ pwd
/home/student/session/01-moving/a/campus/library
```

{{ask You are in `/home/asha/photos`. What does `cat ../notes/todo.txt` read? | `/home/asha/notes/todo.txt`. One up from photos is asha, then down into notes.}}

{{change web path | The same two dots, typed into a website's address, can walk out of the folder it meant to show you}}

{{yt HbgzrKJvDRw | What every folder under / is for}}

# reading | Looking at things
Standing somewhere is nice. Now let's see something. One command at a time.

**`ls` lists what is here.** Give it options to see more:

| Type | You see |
|---|---|
| `ls -l` | the long list: size, owner, date |
| `ls -a` | hidden files too |
| `ls -t` | newest first. `ls -tr`: oldest first |

"Hidden" sounds secret, but it only means that the name starts with a dot, and `ls` leaves such names out to keep the list tidy. No lock at all.

**`cat` prints a file.** All of it, at once. Good for short ones.

```run .
$ head -2 college/timetable.txt
Monday     09:00  Maths
Monday     11:00  Programming
```

**`head` and `tail` show only the start or the end.** `head -3 file` is three lines from the top, `tail -3 file` three from the bottom.

**`less` lets you walk through a long file.** Space goes on, `/word` searches, `q` leaves. **`wc -l` only counts the lines.**

Now a small trap. A file can hold characters you can't see. Windows ends each line with one more of them than Linux does. `cat -v` makes the invisible visible, and `^M` is that extra one:

```run 03-reading/a
$ tail -1 recipe.txt
The secret word is: cardamom
$ cat -v recipe.txt
Chai for the whole lab^M
^M
Boil one cup of water^M
Add tea and ginger^M
Add milk, boil again^M
The secret word is: cardamom^M
```

So if a password you copied out of a file is refused, look at it with `cat -v` before you doubt yourself.

{{ask How do you find out how many lines a file has without looking at them? | `wc -l file`. *wc* stands for word count, `-l` for lines.}}

# making | Making, moving, losing
| Type | It means |
|---|---|
| `mkdir plans` | make a folder (*make directory*) |
| `cp a b` | copy a, call the copy b |
| `mv a b` | move a to b. Also how you rename |
| `rm a` | remove a. For ever |
| `echo hi > a` | write hi into a. Whatever was in there is gone |
| `echo hi >> a` | add hi at the end of a |
| `wc -l < a` | the other way round: the program reads from a |

```run 05-making/b
$ mkdir party
$ echo samosa > party/list.txt
$ echo chai >> party/list.txt
$ cat party/list.txt
samosa
chai
$ cp -r party backup
$ mv backup old-party
$ ls
old-party
party
try.txt
$ rm -r old-party
```

`-r` means *with everything inside*, for folders.

{{case pixar | The day Toy Story 2 disappeared}}
In 1998 Oren Jacob was sitting in Pixar's office, looking at a folder of the film they were making. Files vanished from it while he watched. Somebody had typed a delete command in the wrong place, and it was eating its way through the project. In minutes about 90 percent of the film was gone. Then they reached for the backups, and found out that those had been failing for about a month.

{{film Vanish}}

What saved it was a baby. Galyn Susman, who led the technical side, had been working from home after giving birth, and had a copy of the film on the computer there. She and Oren Jacob wrapped the machine in blankets and drove it back to the studio very slowly.

The copy was good. For days, people compared thousands of files by hand until the film was whole again. Then came the twist: the studio decided that the story itself wasn't good enough, and made nearly all of it again in nine months. *Toy Story 2* opened in November 1999, on time, and was a huge success. Nobody hunted for the person who had typed the command. They repaired the backups. **A backup that nobody has tested is only a hope.**

{{photo pixar | The studio's gate in Emeryville, California}}
{{end}}

<p class="mind">Mind the gap: Linux has no bin. <code>rm</code> doesn't ask, and nothing brings the file back. With a star, look first: <code>ls *.jpg</code>, read the list, then <code>rm *.jpg</code>. The star means "any letters".</p>

{{ask What is in `a.txt` after `echo 1 > a.txt`, `echo 2 >> a.txt`, `echo 3 > a.txt`? | Only `3`. The last `>` emptied the file first.}}

# finding | find and grep
Your machine has thousands of files. Two commands search for you, and people mix them up for years. **`find` looks for the book. `grep` looks for the sentence.** One searches names, the other searches inside.

```run 07-find/a
$ find warehouse -iname 'parcel*'
warehouse/aisle-9/rack-4/top-shelf/PARCEL-0042.txt
$ find warehouse -type d -name 'top*'
warehouse/aisle-9/rack-4/top-shelf
```

Keep the quotes around a star. Without them the shell swaps the star for names in *this* folder before `find` ever sees it.

```run 08-grep/a
$ grep -n password chat.log
601:23:58 Zora: the Wi-Fi password changed to samosa2025
$ grep -o 'changed to [a-z0-9]*' chat.log
changed to samosa2025
$ grep -ci lol chat.log
75
```

| | |
|---|---|
| `-i` | capitals don't matter |
| `-v` | lines *without* the word |
| `-c` | only how many |
| `-n` | with line numbers |
| `-o` | only the part that matched |
| `-r` | go into folders too |

Inside the quotes, `[0-9]` is any digit, and `*` means "as many of the thing before me as there are". That's not the shell's star. Same key, different job.

{{ask Find every file under `letters` that contains the word secret, names only. | `grep -rl secret letters`. `-r` goes into the folders, `-l` prints names instead of lines.}}

{{case ken | Who wrote these old letters?}}
In 1787 and 1788, 85 essays argued for a new American constitution. All were signed *Publius*. Behind the name were Alexander Hamilton, James Madison and John Jay, but for twelve of the essays nobody could say whether Hamilton or Madison had written them.

In the 1960s two statisticians, Frederick Mosteller and David Wallace, solved it by counting small words, the ones nobody thinks about. Hamilton wrote *upon* all the time, Madison almost never. The twelve essays were most likely Madison's.

{{film Overnight}}

About ten years later Lee McMahon, at Bell Labs, wanted to search the same essays with a computer. They were too big for the editor of that time. So Ken Thompson, who had built Unix with Dennis Ritchie, took the search out of the editor and made it a program of its own, overnight. That was `grep`. Brian Kernighan tells the story this way. Thompson himself remembers that their boss, Doug McIlroy, had asked for such a tool. Perhaps both did. You use it for the same thing fifty years later: finding a word in far too much text.

{{photo ken dennis | Ken Thompson and Dennis Ritchie, who built Unix, the system Linux learned from}}
{{end}}

{{yt NTfOnGZUZDk | Brian Kernighan, who was there, tells the story himself}}
{{yt VGgTmxXp7xQ | A calm walk through every option}}

# pipes | Joining programs
This is the lesson people remember. Each Linux program does one small job. The sign `|` hands one program's output to the next, like workers passing a box along a line.

{{film Pipe}}

```run 09-pipes/a
$ head -2 orders.csv
time,student,item,price
13:16,Milos,maggi,25
$ cut -d, -f3 orders.csv | sort | uniq -c | sort -n | tail -1
…
```

The answer is chai, ordered 99 times. Read the line from left to right: keep column three, put equal words together, count neighbours, sort by the count, show the last. `uniq` only compares neighbours, which is why `sort` has to come first.

Build a long line one piece at a time. Run the first part, look, add a `|`, look again. Nobody writes them in one go.

**`$( )` is a different kind of joining.** A pipe gives the text to the next program to *read*. `$( )` puts the text *into your command*, as if you had typed it:

```run 10-one-line/a
$ cat note.txt
Psst. The loose brick is on line number 317 of wall.txt.
$ grep -o '[0-9]*' note.txt
317
$ sed -n 317p wall.txt
brick brick LANTERN brick brick
$ sed -n $(grep -o '[0-9]*' note.txt)p wall.txt
brick brick LANTERN brick brick
```

`sed -n 317p` prints line 317 and nothing else.

Two more signs stand between commands, and they pass nothing along. `;` means: when this one is done, do the next. `&&` means: do the next one only if this one worked.

{{ask How many different items were ordered? | `cut -d, -f3 orders.csv | tail -n +2 | sort -u | wc -l`. `tail -n +2` skips the heading, `sort -u` keeps one of each.}}

{{change web command | When a website glues your word into a line like these, you can bring your own <code>;</code> or <code>|</code>}}

{{yt tc4ROCJYbm0 | Bell Labs, 1982: the people who invented the pipe show it off. Still the best explanation}}

# rights | Who may do what
`ls -l` begins each line with something like `-rw-r-----`. It looks like noise. It's nine light switches.

The first sign only says what it is: `-` for a file, `d` for a folder. The other nine come in threes: first the **owner**, then the owner's **group**, then **everybody else**. Each three are the same questions:

| Letter | You may | Worth |
|---|---|---|
| `r` | read it | 4 |
| `w` | write, so change it | 2 |
| `x` | run it as a program | 1 |
| `-` | not allowed | 0 |

Add them up and each three becomes one number: `rw-` is 4 + 2 = 6. So the line above is 640: the owner reads and writes, the group reads, the others get nothing.

{{film Rights}}

Flip them yourself:

{{demo rights}}

```run 11-rights/a
$ ./hello.sh
bash: ./hello.sh: Permission denied
$ chmod +x hello.sh
$ ./hello.sh
You gave me the right to run. Thank you.
$ stat -c %a hello.sh
755
```

On a folder the letters shift a little: `r` lets you see the names inside, `w` lets you add and delete them, `x` lets you walk in.

One user is not stopped by any of this: **root**, the owner of the machine. `sudo` in front of a command means "do this one as root". So read a line twice before you paste it after `sudo`.

{{ask A key file has the rights 644 and `ssh` refuses to use it. Why, and what helps? | Everybody on the machine may read it, so it isn't secret. `chmod 600 key` leaves reading and writing to you alone.}}

{{yt LnKoncbQBsM | The same idea in six minutes, in a real terminal}}

# links | Signposts and fakes
A **link** is a file that only says "look over there". Programs follow it without telling you. Signposts may point to signposts, and `readlink -f` walks to the very end:

```run 12-which-links/a
$ cat START
The end of the trail: the treasure is a good night's sleep.
$ readlink START
signs/one/arrow
$ readlink -f START
/home/student/session/12-which-links/a/signs/three/treasure.txt
```

You make one with `ln -s target name`.

Commands can fool you in a similar way. In the film about Enter the shell went looking for `ls` in a list of folders. That list is a plain setting called `PATH`, and the first match wins. Put a folder in front of it with your own `ls` inside, and *that* one runs.

```run 12-which-links/b
$ echo $PATH | cut -d: -f1-2
/usr/local/sbin:/usr/local/bin
$ PATH=/opt/session/tricks:$PATH
$ date
Fake date: it is always 1991 here.
$ type -a date
date is /opt/session/tricks/date
date is /usr/bin/date
date is /bin/date
$ /usr/bin/date +%Z
UTC
```

When a command behaves strangely, ask `type -a name`. A full address such as `/usr/bin/date` skips the search, so nobody can slip a fake in between.

{{ask Why doesn't the shell run programs from the folder you stand in, and why do you write `./hello.sh`? | The current folder isn't in `PATH`, on purpose. Otherwise a file called `ls` in some shared folder would run instead of the real one. `./` is a full answer to "which one?": this one, right here.}}

# programs | What is running?
A **program** is a file. A **process** is that program while it runs, and every process gets a number, its **PID**.

```run 13-programs/a
$ pgrep -lf session-radio
…
$ kill -10 $(pgrep -f session-radio)
$ sleep 1 ; cat heard.txt
Signal 10 heard. The message: the old mill, at noon. Bring chai.
```

`kill` has a terrible name. It sends a **signal**, a small number, and the program decides what to do about it. 15 is "please stop" and what you get without a number. 2 is what `Ctrl`+`C` sends. 10 and 12 are free for programs to use as they like, as this radio does. Only 9 is a real kill: the kernel stops the process, and the program isn't asked.

Linux also shows every process as a folder, `/proc/PID`. Two things in it are worth knowing:

- `environ` holds the settings it was started with. People put passwords there, and forget that the same user can read them.
- `fd` holds the files it has open. And that leads to a small wonder:

{{film Deleted}}

```run 14-proc/b
$ ls
try.txt
$ cat /proc/$(pgrep -f session-keeper)/fd/5
A deleted file, still open. Whoever holds a file can read it, deleted or not.
$ tr '\0' '\n' < /proc/$(pgrep -f session-courier)/environ | grep GOING
GOING_TO=the-hill-station
```

`tr` swaps one character for another. Here it turns the invisible zeros between the settings into new lines.

{{ask A process ignores `kill 4242`. What now? | Give it a moment, it may be tidying up. Then `kill -9 4242`. Not the other way round: with 9 it can't save anything.}}

{{yt LfC6pv8VISk | Finding, stopping and pausing processes, with a lot of coffee}}

# ssh | Another computer
`ssh` opens a shell on a different machine. After you log in, every line you type runs *there*. Your practice machine has a door for it too:

```text
ssh student@localhost -p 2222        password: student
```

`student` is the user, `localhost` is the computer (this one), and `2222` is the **port**. One computer has one address and many numbered doors.

- The first time, it shows a fingerprint and asks if you trust this computer. Type `yes`. If another machine ever answers at that address, `ssh` warns you loudly.
- Your password doesn't appear while you type. No stars either: they would tell how long it is.
- Everything on the way is encrypted. `exit` brings you home.

**You've finished Linux.** You can walk around a machine you've never seen, read what's there, find one line in a million, join commands and look inside a running program. That's all the Linux you need for the other four subjects.

{{ask You typed `ls` and see somebody else's files. What happened? | You are probably still logged in on the other machine. `hostname` tells you which computer you are on.}}

{{change codes hash | That fingerprint is a hash. Here is what it can and can't do}}

{{yt ORcvSkgdA58 | What travels over the wire, on paper with a pen}}
