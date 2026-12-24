title: The Detective line
lede: No code, no breaking in. Only things everybody can see, and the patience to look twice. The trade calls it OSINT, open-source intelligence. Journalists use it, rescue teams use it, and so can you.

# search | Asking precisely
First the rule, because this one works on people. **Never collect things about a private person.** One detail is harmless. Ten together can show a stranger where somebody lives. Practise on places, on history, on yourself.

Search engines understand more than words:

| You type | You get |
|---|---|
| `"old stone bridge"` | exactly these words, in this order |
| `site:nasa.gov moon` | only pages of this website |
| `jaguar -car` | without this word |
| `filetype:pdf timetable` | only PDFs |
| `"old bridge" site:gov -painting` | all of it together |

A page was changed or is gone? The [Wayback Machine](https://web.archive.org) has been photographing the web since 1996. Paste the address, pick a day.

{{ask You want the menu a restaurant had last year. Its site shows only today's. | Look up the site in the Wayback Machine, or search for the restaurant's name with `filetype:pdf`: old menus are often still lying around.}}

{{yt qwA6MmbeGNo | Four and a half hours. The part on search operators is worth it alone}}

# photos | What a photo carries
A phone writes notes into each photo: the camera, the second, and often the exact spot. These notes are called **EXIF**.

```run 17-detective/a
$ exiftool -Make -Model -DateTimeOriginal holiday.jpg
Make                            : Lantern
Camera Model Name               : Pocket 3
Date/Time Original              : 2025:03:14 18:42:10
$ exiftool -n -p '$GPSLatitude, $GPSLongitude' holiday.jpg
18.922, 72.8347
```

Put these two numbers into any map. The first is how far north of the equator, the second how far east of Greenwich, near London. A minus turns them to south and west.

Most chat apps and social networks throw the notes away. Sent "as a file", they usually stay. Before you post a photo of your room: `exiftool -all= photo.jpg`, or switch off location in the camera.

**Who took it first?** Search with the picture itself (Google Lens, Bing, TinEye) and compare the copies. Every time somebody cuts an edge off, that edge is gone for good. So a copy that still has the full edge can't come from one that lost it.

{{ask The EXIF says 2025, but there is a poster for a 2023 concert on the wall. Which one do you believe? | Neither alone. A camera's clock can be wrong or set by hand, and posters hang around for years. You need a third thing that fits only one of the two.}}

{{change files magic | How to be sure it's a photo in the first place}}

{{yt d3NsT8lJRlE | Five ways to read a photo's notes}}

# place | Where was this?
No notes in the photo? Then read the photo. Start big, end small:

- **Country:** script on the signs, side of the road, plugs, number plates.
- **Region:** plants, roofs, mountains, the shape of the power poles.
- **City:** a shop with one branch, a bus line, a phone number's first digits.
- **The spot:** two or three things you can also find on a map.

And then the nicest trick of all, because nobody can fake it: the order in which things stand.

{{film Window}}

A photo from a window is a list from left to right. Stand at each possible house on the map, look the same way, and write down your own list. Usually only one fits.

{{ask Two towers in a photo look equally tall. On the map one is twice as high. What does that tell you? | The taller one is about twice as far away. Together with the direction, that nearly gives you the photographer's spot.}}

{{yt RoqWbpZUOSo | A professional finds real places from single photos}}
{{yt cMsaj4SSwCw | The same thing at frightening speed}}

# zones | Whose clock is that?
A post says "lunch break" and your phone shows 23:30. Nobody is lying. The writer sits somewhere else.

{{film Zones}}

{{demo zones}}

The recipe: turn everything into **UTC** first, then into the place you need. India is UTC plus 5:30, so its clocks are *ahead*. From India to UTC you take 5:30 away.

```run .
$ TZ=America/New_York date -d 'TZ="Asia/Kolkata" 2025-01-15 23:30' +%H:%M
13:00
```

Two traps. Some websites show times in *your* clock, others in *theirs*, and it's often written at the very bottom of the page. And many countries change their clocks in summer, on different days. India and Japan don't.

{{ask Someone in Tokyo (UTC+9) calls you at 08:00 their time. What time is it in India? | 08:00 minus 9 is 23:00 UTC the day before. Plus 5:30 is 04:30. Let it ring.}}

{{change files clocks | When two clocks in the same building disagree}}

{{yt -5wpm-gesOY | Tom Scott loses his mind over time zones, and he's right}}

# alibi | Crossing out
"I couldn't have done it, I was on the evening train." An alibi is only a list of claims, and each claim can be checked somewhere.

| They say | Ask | Not |
|---|---|---|
| it was sunny | the measured weather | the forecast |
| I took the 18:45 | the railway's notices for that day | the timetable |
| I ate at the inn | its opening hours on that date | what it serves |
| I saw the show | the review, a day later | the poster |

See the pattern on the right? Those are all *plans*. A plan is not what happened.

The same works for a false name. You know when the real person was busy in front of an audience. Every account that wrote something at such a moment is crossed out.

```run 17-detective/c
$ head -4 stage.txt
The singer was on stage, without a phone:
monday     16:00 to 17:00
tuesday    12:00 to 13:00
wednesday  09:00 to 10:00
$ grep -e monday,16 -e tuesday,12 -e wednesday,09 posts.csv | cut -d, -f1 | sort -u
mosscat
paperboat
quietfox
```

Four accounts were possible and three are out. That leaves `teacup77`. And if *everybody* is out? Then one of your facts is wrong. Check the clock first: whose time zone is that website using?

Two habits protect you from fooling yourself. Look for what speaks *against* your favourite answer. And want three clues that don't depend on each other before you say a name.

{{ask Somebody wrote about the winner an hour before it was announced. What follows? | They were there, or know somebody who was. But only if both times come from the same clock. Check that first.}}
