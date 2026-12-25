title: Files
lede: A file knows more than it shows: what it really is, who made it, what was glued to its end. Files have saved films, exposed spies, and caught a murderer after thirty-one years.

# what | What is a file?
A file is a row of numbers with a name on it. That's the whole secret. A photo is numbers that say which colour each dot has. A song is numbers that say where the speaker should be. A text is numbers that stand for letters.

So why does a double click open a picture as a picture? Because your computer looks at the *ending* of the name, `.jpg`, and trusts it. And it writes a few notes along with the file, which you never asked for: who made it, when, and with which program. These notes are called **metadata**, data about the data.

Most people don't know they're there. One man really should have.

{{case floppy | Thirty-one years, and then a floppy disk}}
From 1974 to 1991 a man murdered ten people around Wichita, Kansas. He wrote letters to the police and the newspapers, and he was never caught. In 2004 he began to write again. Detective Ken Landwehr answered him in public. His plan was simple: keep the man talking.

He asked the police in a letter: if he sent a floppy disk, could it be traced to him? *Be honest.* They answered with a small advertisement in the newspaper that it would be all right. In February 2005 the disk arrived.

{{film Floppy}}

There was one harmless text on it. But Randy Stone, the computer man of the Wichita police, saw that the disk still held the remains of a deleted Word document, and in its metadata stood the words *Christ Lutheran Church* and *Dennis*. A quick web search: the president of that church's council was called Dennis Rader. The detectives needed more than a name, so they compared DNA from the crimes with that of a relative of his. It fitted. On 25 February, nine days after the disk had come, he was arrested.

Rader asked Landwehr why he had lied to him about the disk. *Because I was trying to catch you*, said Landwehr. Rader confessed to all ten murders. In August 2005 he got ten life sentences, one after the other.

{{end}}

{{ask You delete a sentence, save, and send the file. Is the sentence gone? | Don't bet on it. Some programs keep old versions and comments inside the file, and a deleted file stays on a disk until something is written over it.}}

# magic | Names lie, bytes don't
The ending of a file name is a sticker. Rename `cat.png` to `essay.pdf` and nothing inside changes. The truth is in the first few bytes, and people really call them **magic bytes**.

{{film Magic}}

```run 16-files-that-talk/a
$ file holiday.txt sunset.jpg song.doc
holiday.txt: PNG image data, 960 x 640, 8-bit colormap, non-interlaced
sunset.jpg:  ASCII text
song.doc:    PDF document, version 1.4
$ head -c 4 holiday.txt | xxd -p
89504e47
$ zcat < poem.mp3
I was folded small.
```

| First bytes | In letters | It is |
|---|---|---|
| `89 50 4e 47` | `.PNG` | a PNG picture |
| `ff d8 ff` | | a JPEG photo |
| `25 50 44 46` | `%PDF` | a PDF |
| `50 4b 03 04` | `PK` | a ZIP, and also Word files and Android apps |
| `1f 8b` | | gzip |
| `7f 45 4c 46` | `.ELF` | a Linux program |

In `xxd`'s output, the left column is the position, the middle is the bytes in hex, and the right shows the same bytes as letters, with a dot where there is no letter.

{{ask You unzip a Word document. Does that work? | Yes. A `.docx` starts with `PK`: it's a ZIP with text and pictures inside. Try `unzip -l essay.docx`.}}

{{change detective photos | Photos carry notes about where and when they were taken}}

# strings | Words between the noise
A program is mostly bytes that mean nothing to you. But its messages are in there, in plain letters. `strings` prints every run of four or more readable ones:

```run 16-files-that-talk/b
$ strings kettle.bin | grep key
note to myself: the spare key is under the blue pot
```

That's why a password written into a program is not hidden, no matter how it was built.

Pictures have an end mark, and viewers stop reading there. So whatever is glued on behind it stays invisible, and the picture still opens:

```run 16-files-that-talk/b
$ file postcard.png
postcard.png: PNG image data, 960 x 640, 8-bit colormap, non-interlaced
$ tail -c 54 postcard.png

This line was glued on after the end of the picture.
```

{{ask A tiny drawing of three colours is 40 MB big. What do you think, and what do you type? | Something else is in there. `strings file | tail`, and `binwalk file` if you have it: it searches for other files' magic bytes in the middle.}}

{{case none | The spies who hid text in pictures}}
Donald Heathfield was a consultant near Boston. Tracey Foley sold houses. They had two sons. Their real names were Andrey Bezrukov and Yelena Vavilova, and they were Russian spies. In June 2010 the FBI arrested them and eight others in American suburbs, all with ordinary lives. For some of them, the court papers describe how they reported home: with a special program they hid texts inside ordinary pictures and put those on public websites. Whoever looked saw a picture. Moscow downloaded it and took the text out again.

The idea is called **steganography**, hidden writing. It's the second of the [three ways to keep a secret](codes.html#secret). The hiding place was good. But the FBI had been watching for years, and when they secretly searched a home they found the oldest mistake there is: the password, 27 characters long, written on a piece of paper.

{{film Suburbs}}

And in Moscow somebody had told on them. A Russian court later named Colonel Alexander Poteyev and convicted him in his absence. Twelve days after the arrest two planes stood side by side in Vienna. The ten, among them Anna Chapman, who had become famous overnight, went home to Russia. Four prisoners came the other way. One of them was Sergei Skripal. In 2018 he was poisoned in England, and survived.
{{end}}

{{yt TWEXCYQKyDc | A cleverer way to hide: inside the colours themselves}}

# diff | Spot the difference
Two files of eighty lines, one line changed. Don't look. Let `diff` look.

```run 16-files-that-talk/b
$ diff monday.txt tuesday.txt
42c42
< shelf 42  ok
---
> shelf 42  one book missing
```

`<` is the first file, `>` the second, and `42c42` says: line 42 **c**hanged. `a` means added, `d` deleted. No output at all means they are the same.

For files that aren't text, or for a thousand of them, compare fingerprints: `sha256sum *` and look for the odd one out.

{{ask Two files have the same size and the same date. Are they equal? | You can't know. Dates can be set by hand (`touch -d`). `diff` or a hash will tell you.}}

# clocks | Two clocks, one truth
Machines write diaries, called **logs**. Every line has a time, and every time comes from that machine's own clock. Clocks are wrong more often than people think.

{{film Clocks}}

{{case stoll | A spy for 75 cents}}
In August 1986 Clifford Stoll, an astronomer, started a new job looking after the computers of a laboratory in Berkeley. One of his first tasks was a boring one. Two programs counted how long people used the computers, and their results differed by 75 cents. Find out why.

He could have shrugged. Instead he found nine seconds of computer time that nobody had paid for, and behind them a stranger who had no business being there. Stoll put printers on the incoming lines and let them write down every key the visitor pressed. He kept a diary with exact times and compared it with the records of the phone companies, night after night.

{{film Cents}}

The line led to Virginia, up to a satellite and down in Germany. But the last piece took more than an hour to trace, and the visitor never stayed that long. Stoll's girlfriend, Martha Matthews, had the idea: give him something to read. They invented a whole department, thousands of dull pages, and a secretary who didn't exist, Barbara Sherwin. The stranger read and read, and the line was traced to Markus Hess in Hanover. Months later a man in Pittsburgh wrote a letter to the invented secretary. So somebody had passed the pages on.

Hess and his friends had been selling what they found in American military computers to the Soviet secret service, the KGB. In February 1990 a German court found him and two others guilty. Hess got twenty months, suspended. Stoll wrote a book about it, *The Cuckoo's Egg*. **The smallest thing that doesn't add up is where you start.**

{{end}}

The recipe:

1. Find one event that both machines saw.
2. The difference between the two times is how far apart the clocks are.
3. Move *all* times of one diary by that much. Now you can compare.

```run 16-files-that-talk/c
$ grep bell *.txt
gate-clock.txt:14:11  bell rang
library-clock.txt:14:06  bell rang
…
$ date -d '14:19 5 minutes' +%H:%M
14:24
```

A **slow** clock shows too little, so you add. A fast clock shows too much, so you take away. Draw it. Everybody gets this wrong in their head.

{{ask The door's clock is 10 minutes slow and writes 14:00. The gate's clock is 3 minutes slow. What did the gate show at that moment? | The true time was 14:10. The gate shows 3 less: 14:07. With two wrong clocks, always go through the right time.}}

{{change detective zones | The same thinking, for the whole planet}}
