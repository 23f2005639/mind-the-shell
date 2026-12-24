title: The Linux line
lede: A black window, a blinking line, and nobody telling you what to do. Ten stations from here you will move around in it without thinking, find anything, and join small programs into one that does exactly what you want.

# enter | Press Enter
You type `ls photos` and press Enter. Names appear. It feels like one thing happened, but four did, and almost every beginner's error message comes from mixing them up.

{{film Enter}}

The **terminal** is only the window. The **shell** is the program inside it that reads your line; yours is called `bash`. The **program** (`ls`) is a small file on the disk that does one job. The **kernel** is Linux itself, the only one allowed to touch the hardware.

The shell cuts your line at the spaces. That one rule explains a lot:

- `cd..` fails, because it is one word and no program has that name. `cd ..` is two.
- `cat my notes.txt` asks for two files. `cat 'my notes.txt'` asks for one.
- `*`, `~`, `>` and `|` are read by the shell, before the program starts. Quotes tell it: hands off.

```run .
$ echo *.txt
welcome.txt
$ echo '*.txt'
*.txt
$ which ls
/usr/bin/ls
$ type cd
cd is a shell builtin
```

Words with a dash are **options**: they say *how*. `ls -l` is the long list. Short ones can share a dash, so `ls -l -t -r` is `ls -ltr`. Forgot one? `man ls` opens the manual (`q` leaves it), and `ls --help` prints a short version.

{{ask Why does `Cat notes.txt` fail? | Capitals count. The shell looks for a file called `Cat`, and there is none.}}

{{yt I4EWvMFj37g | The fast tour}}
{{yt ZtqBQ68cfJc | The long one, for a weekend. It has chapters, so jump to the command you need}}

# tree | Where am I?
There is no `C:` here. Linux has one tree of folders, and everything hangs from the top, which is called `/`. At any moment you stand in exactly one folder. Most "file not found" errors mean you're standing somewhere else than you think.

{{film Tree}}

An address that starts with `/` counts from the top and works from anywhere. An address without it starts where you stand. `..` is one up, `.` is right here, `~` is your home.

Try it. This little shell runs in your browser, and nothing in it can break:

{{demo path}}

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

Press **Tab** after the first letters of a name and the shell finishes it. It saves typing, and it proves the name exists.

{{ask You are in `/home/asha/photos`. What does `cat ../notes/todo.txt` read? | `/home/asha/notes/todo.txt`. One up from photos is `asha`, then down into `notes`.}}

{{change web path | The same two dots, typed into a website's address, can walk out of the folder it meant to show you}}

{{yt HbgzrKJvDRw | What every folder under / is for}}

# reading | Looking at things
`ls` lists, `cat` prints. The rest is choosing the right one for the size of the thing.

| You want | Type |
|---|---|
| sizes, owners, times | `ls -l` |
| hidden files too (their names start with a dot) | `ls -a` |
| newest first, or oldest first | `ls -lt`, `ls -ltr` |
| a short file | `cat file` |
| the first or last lines | `head -3 file`, `tail -3 file` |
| to walk through a long one | `less file` (Space, `/word`, `q`) |
| only the number of lines | `wc -l file` |

"Hidden" is a big word for very little. A name that starts with a dot is left out of the list, and that's all. No lock.

Now a trap. A file can hold characters you can't see. Windows ends each line with one more of them than Linux does. `cat -v` shows the invisible ones, and `^M` is that extra character:

```run 03-reading/a
$ cat recipe.txt | tail -1
The secret word is: cardamom
$ cat -v recipe.txt | tail -1
The secret word is: cardamom^M
```

So if a password you copied out of a file is refused, look at it with `cat -v` before you doubt yourself.

{{ask Three files were made one after another. How do you read them in the order they were written? | `cat $(ls -tr)`. The part in `$( )` runs first and leaves the names behind, oldest first. That trick has its own station: [Joining programs](#pipes).}}

# making | Making, moving, losing
```run 05-making/b
$ mkdir -p party/food
$ echo samosa > party/food/list.txt
$ echo chai >> party/food/list.txt
$ cat party/food/list.txt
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

`mv` moves, and it also renames, because to Linux that is the same thing: the file gets a new address.

Two signs look alike and are not:

- `>` empties the file first, then writes.
- `>>` adds to the end.

The shell empties the file *before* the program even starts. That's how `sort list.txt > list.txt` leaves you with nothing.

<p class="mind">Mind the gap: there is no bin. <code>rm</code> doesn't ask, and there is no undo. With a star, look first: run <code>ls *.jpg</code>, read the list, then <code>rm *.jpg</code>.</p>

{{ask What is in `a.txt` after `echo 1 > a.txt`, `echo 2 >> a.txt`, `echo 3 > a.txt`? | Only `3`. The last `>` emptied the file.}}

# finding | find and grep
People mix these two up for years. **`find` looks for the book. `grep` looks for the sentence.** One searches names, the other searches inside.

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
…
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

{{yt NTfOnGZUZDk | Brian Kernighan, who was there, tells how grep was born in one night}}
{{yt VGgTmxXp7xQ | A calm walk through every option}}

# pipes | Joining programs
This is the station people remember. Each Linux program does one small job. The sign `|` hands one program's output to the next, like workers passing a box along a line.

{{film Pipe}}

```run 09-pipes/a
$ head -2 orders.csv
time,student,item,price
…
$ cut -d, -f3 orders.csv | sort | uniq -c | sort -n | tail -1
…
```

Read it from left to right: keep column three, put equal words together, count neighbours, sort by the count, show the last. `uniq` only compares neighbours, which is why `sort` has to come first.

Build a long line one piece at a time. Run the first part, look, add a `|`, look again. Nobody writes them in one go.

**`$( )` is a different kind of joining.** A pipe gives the text to the next program to *read*. `$( )` puts the text *into your command*, as if you had typed it:

```run 10-one-line/a
$ cat note.txt
…
$ grep -o '[0-9]*' note.txt
317
$ sed -n 317p wall.txt
brick brick LANTERN brick brick
$ sed -n $(grep -o '[0-9]*' note.txt)p wall.txt
brick brick LANTERN brick brick
```

`sed -n 317p` prints line 317 and nothing else.

{{ask How many different items were ordered? | `cut -d, -f3 orders.csv | tail -n +2 | sort -u | wc -l`. `tail -n +2` skips the heading, `sort -u` keeps one of each.}}

{{change web command | When a website glues your word into a line like these, you can bring your own <code>;</code> or <code>|</code>}}

{{yt tc4ROCJYbm0 | Bell Labs, 1982: the people who invented the pipe show it off. Still the best explanation}}

# rights | Who may do what
`ls -l` begins each line with something like `-rw-r-----`. It looks like noise. It's nine light switches.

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

Commands can fool you in a similar way. At the first station the shell went looking for `ls` in a list of folders. That list is a plain setting called `PATH`, and the first match wins. Put a folder in front of it with your own `ls` inside, and *that* one runs.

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

{{ask You typed `ls` and see somebody else's files. What happened? | You are probably still logged in on the other machine. `hostname` tells you which computer you are on.}}

{{change codes hash | That fingerprint is a hash. Here is what it can and can't do}}

{{yt ORcvSkgdA58 | What travels over the wire, on paper with a pen}}
