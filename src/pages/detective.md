title: Detective work
lede: No code, no breaking in. Only things everybody can see, and the patience to look twice. This is how a tax officer found a man the whole FBI was looking for: with a search engine, on a weekend.

# osint | What does a detective do online?
In old films the detective finds a cigarette end and knows everything. Today people drop such things all day long: posts, photos, reviews, a like at three in the morning. One is worth nothing. The work is putting them next to each other.

It has a long name, **open-source intelligence**, OSINT for short. *Open source* means: anybody could have looked. Journalists use it to check whether a video is real. Rescue teams use it to find people after an earthquake. Police use it, and companies too.

{{case ulbricht | Found with a search engine}}
From 2011 there was a hidden market on the internet, called Silk Road, where people bought drugs. It could only be reached through software that hides where you are. Its boss called himself Dread Pirate Roberts. The FBI, the drug police and Homeland Security hunted him for two years.

Gary Alford worked for the tax office. He had one simple thought: when somebody opens a shop, he has to tell people about it. So who wrote about Silk Road *first*? He asked Google, and limited the search to the time before anybody knew the name.

{{film Search}}

He found a post from January 2011 by somebody called *altoid*, who recommended the new shop. It had been deleted, but another user had quoted it. And altoid had written elsewhere too. Months later he was looking for a programmer, and asked people to write to a Gmail address. The address was his full name.

It was Ross Ulbricht, 29, from Texas, who lived in San Francisco. It took months until Alford's colleagues believed him. On 1 October 2013 Ulbricht sat in a public library with his laptop open. Two agents behind him pretended to quarrel, he turned round, and a third took the laptop. He was still logged in as the boss of Silk Road.

In 2015 he was sentenced to life in prison. Two of the hunters went to prison too: Carl Force of the drug police and Shaun Bridges of the Secret Service had stolen bitcoins during the case. In January 2025, after more than eleven years, President Donald Trump pardoned Ulbricht. **The internet remembers what you wrote before you became careful.**

{{end}}

{{ask Why did Alford search for the *oldest* mention and not the newest? | At the beginning only one person knew about the shop. The first to talk about something is often the one who made it.}}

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

{{case mcafee | The photo that said where}}
In 2012 John McAfee, who had become rich with the antivirus program that bears his name, was on the run. His neighbour in Belize, Gregory Faull, had been shot dead in his house by the sea, the police wanted to question him, and he had disappeared. Nobody knew which country he was in.

Rocco Castoro and Robert King, two reporters from the magazine *Vice*, were allowed to travel with him. On 3 December they proudly put a photo of him online, taken with an iPhone. The headline boasted that they were with him. The photo told everybody where.

{{film Pool}}

Within hours a reader had looked at the EXIF notes. They held the exact place: beside a swimming pool in Guatemala. McAfee first claimed he had faked the numbers. The next day he admitted that he was there. On 5 December he was arrested. He played a heart attack to win time, and was sent to the United States.

Nobody ever charged him with the murder, and he always denied it. A civil court told him to pay Faull's family 25 million dollars, and he never did. In 2020 he was arrested in Spain because of taxes. On 23 June 2021, the day a court agreed to send him home, he was found dead in his cell. Who killed Gregory Faull? Nobody has ever been convicted.

{{end}}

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

{{case higgins | A truck, a billboard and a missile}}
On 17 July 2014 a passenger plane, flight MH17, was shot down over eastern Ukraine. All 298 people on board died, 80 of them children. Everybody blamed somebody else.

Eliot Higgins had no training for this. He had lost his job in an office in England and begun to look at war videos on his sofa. With a group of volunteers, called Bellingcat, he collected what people along the roads had posted that day: short videos and photos of a missile launcher on a truck. In one video a billboard could be seen. Russia's ministry of defence said it stood in one town. The volunteers found the same billboard, the same poles and the same trees in another, and a man who lived there went and photographed them.

{{film Billboard}}

Place by place they drew the launcher's route: from Russia to Donetsk, to a field near Snizhne, and back to Russia with one missile less. Official investigators from five countries checked everything themselves. In 2018 they said that the launcher came from Russia's 53rd missile brigade, in Kursk.

In November 2022 a Dutch court found three men guilty of murder: Igor Girkin, Sergey Dubinskiy and Leonid Kharchenko. A fourth, Oleg Pulatov, was acquitted. The three got life in prison, but none of them came to court, and Russia denies everything. Girkin has been in a Russian prison since 2024 for something else: inciting extremism, after he had criticised how Russia fights its war.

{{photo higgins | Eliot Higgins}}
{{end}}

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

{{case satoshi | The man who never wrote at breakfast}}
Nobody knows who invented Bitcoin. In October 2008 somebody using the name Satoshi Nakamoto published the plan. In January 2009 it started, and Hal Finney, a programmer in California, got the first ten coins ever sent. He, she or they wrote more than 500 posts in a forum, handed over to Gavin Andresen in 2011, and fell silent. About a million coins have lain there ever since.

Stefan Thomas, a programmer from Switzerland, had an idea: he put the *time* of each post in a chart. Between 5 and 11 in the morning, London winter time, there was almost nothing. That looks like sleep. For somebody in Japan it would be the afternoon, a strange time to sleep every day for years. On the east coast of America it is midnight to six.

{{film Asleep}}

Proof? No. Maybe Satoshi worked nights. But it's a real clue, and it came from nothing but clocks.

Others were surer, and wrong. In 2014 a magazine said it was Dorian Nakamoto, in California. He said no, and there was never any proof. Craig Wright said that it was he. In 2024 a judge in London, James Mellor, decided that he wasn't, and that his papers were forged. To this day nobody knows.

{{photo satoshi | A statue for somebody nobody has seen, in Budapest. Its face is a mirror}}
{{end}}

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
