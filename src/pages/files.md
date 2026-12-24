title: The Files line
lede: A file knows more than it shows. What it really is, what was glued to its end, what changed since yesterday, and at what time, by whose clock.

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
