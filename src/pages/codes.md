title: Codes
lede: People have had secrets for as long as they have had neighbours. This part starts with how messages were hidden before anyone thought of a code, and ends with the one code nobody can break.

# secret | Three ways to keep a secret
You want to tell a friend something, and somebody is listening. What can you do?

1. **Carry it yourself.** Nobody can listen to a wire you don't use.
2. **Hide it.** The listener doesn't know there is a message.
3. **Lock it.** Everybody may see it, but only your friend can read it. That's a **code**, and the rest of this part is about it.

All three have been used by real people, with a lot at stake. Two of them lost.

{{case osama | The most wanted man in the world had no internet}}
For years the United States listened to every phone and every network it could, searching for Osama bin Laden, who had ordered the attacks of 11 September 2001. They heard nothing, because there was nothing to hear. His house in Abbottabad, Pakistan, had no phone line and no internet.

And still he sent emails. He typed them on a computer that was connected to nothing, and saved them on a USB stick. A courier he trusted carried the stick to an internet café far away, pasted the text into an email, and sent it. The answers came home on the same stick.

{{film Courier}}

It worked for years, and it had one weak point: the courier was a person. People knew him as Abu Ahmed al-Kuwaiti. It took the CIA years to find his real name, Ibrahim Saeed Ahmed. In August 2010 they found him in Peshawar, followed his car, and he led them to a big house with very high walls, where people burned their own rubbish and one man walked in the yard but never went out.

Leon Panetta, the director of the CIA, told President Barack Obama. Nobody could promise him who the man in the yard was. In the night of 2 May 2011 soldiers landed at the house. Bin Laden, the courier and three more people were killed. The soldiers carried away computers and about 100 USB sticks, with the emails on them.

You may have heard that he hid messages inside pictures. That was reported in 2001, but nobody has ever proved it. Hiding in pictures is real, though. You'll meet it at [Words between the noise](files.html#strings).

{{photo compound usb | The house, marked by the CIA on a picture from above, and an ordinary USB stick}}
{{end}}

{{case petraeus | The email that was never sent}}
In 2012 David Petraeus was director of the CIA, and had a secret relationship with his biographer, Paula Broadwell. They shared one email account. One wrote a message and didn't send it, but left it in the *drafts*. The other opened the same account and read it there. No email ever travelled, so there was nothing to catch on the way. An official said the trick was known to terrorists and teenagers alike.

{{film Drafts}}

It failed for a simple reason. In May 2012 Jill Kelley, in Florida, got nasty emails from somebody she didn't know, and told an FBI agent, Frederick Humphries. The name on the emails was false, but every login had left the address of a network. The networks belonged to hotels. One guest had been in all of them on the right days: Paula Broadwell. In her mail the FBI found the shared account. The drafts had been lying on the provider's computer the whole time.

Petraeus resigned on 9 November 2012. Nobody was charged because of the emails. But he had also given Broadwell his notebooks, which were full of secret information, and in 2015 he pleaded guilty to that: two years on probation and a fine of 100,000 dollars. **Not sending something doesn't mean it isn't stored.**

{{end}}

{{ask Carry, hide or lock: which one is a sealed envelope? | None of them, quite. Whoever opens it can read it. It only shows that somebody did. Remember that when you meet Base64.}}

# letters | Letters are numbers
A computer can't store an A. It stores the number 65, and everybody agreed that 65 means A. The list of who is which number is called **ASCII**. One such number, from 0 to 255, is a **byte**.

The same number can be written in several ways, the way 12 and "a dozen" are the same amount of eggs:

| Letter | Normal | Binary | Hex | Octal |
|---|---|---|---|---|
| `A` | 65 | `01000001` | `41` | `101` |
| `a` | 97 | `01100001` | `61` | `141` |
| `0` | 48 | `00110000` | `30` | `060` |

Flip the switches. Each one is worth twice its neighbour on the right:

{{demo byte}}

**Hex** counts to sixteen with one sign, 0 to 9 and then a to f, so two signs are exactly one byte. That's why people look at files in hex.

```run 15-codes/a
$ echo -n Hi | xxd -p
4869
$ xxd -r -p two.txt ; echo
Bring your umbrella
$ printf '\101\n'
A
```

{{ask What does `01001000 01101001` say? | 64 + 8 = 72 is `H`. 64 + 32 + 8 + 1 = 105 is `i`. It says Hi.}}

{{change files magic | Every kind of file begins with its own few bytes. Read them, and names can't lie to you any more}}

{{yt H4l42nbYmrU | Letters to binary and back, slowly}}

# base64 | Base64
You have seen it: long strings of capitals, small letters and digits, often with `=` at the end. It looks secret. It isn't.

Old mail systems could only carry plain letters, so somebody needed a way to write *any* bytes with a few harmless signs. That's all Base64 is.

{{film Base64}}

```run 15-codes/a
$ cat one.txt
VGhlIGxpYnJhcnkgb3BlbnMgYXQgc2V2ZW4K
$ base64 -d one.txt
The library opens at seven
```

Three letters go in, four signs come out. If the last group isn't full, `=` fills it up.

<p class="mind">Mind the gap: an encoding has no key. Whoever sees Base64 can read it. If a website "protects" something this way, it's not protected.</p>

{{ask `echo hello | base64` and `echo -n hello | base64` give different answers. Why? | `echo` adds a line end, and that is one more byte to encode. `-n` leaves it out.}}

{{change web trust | Cookies and addresses are full of Base64. Decode it, change it, encode it again}}

{{yt aUdKd0IFl34 | One example, done by hand}}

# caesar | Caesar
Julius Caesar moved every letter three places along the alphabet. The number of places is the key.

{{film Caesar}}

Turn it yourself. Can you read the message?

{{demo caesar}}

There are two ways in without the key. The lazy one: only 25 shifts exist, so try them all. The clever one: count the letters. In English **e** is the most common, and moving the alphabet doesn't hide that.

```run 15-codes/b
$ cat caesar.txt
aol whyjls pz bukly aol aopyk ilujo
$ tr 'h-za-g' 'a-z' < caesar.txt
the parcel is under the third bench
```

`tr` takes two lists and swaps the first letter of one for the first letter of the other, and so on. **ROT13** is Caesar with 13. The alphabet has 26 letters, so doing it twice brings you home, and one command both locks and opens: `tr 'A-Za-z' 'N-ZA-Mn-za-m'`.

{{ask Mirror codes swap a with z, b with y, and so on. Which `tr` undoes that? | `tr 'a-z' 'zyxwvutsrqponmlkjihgfedcba'`. The same command does both directions, like ROT13.}}

{{case mary | A queen who trusted her code}}
In 1586 Mary, Queen of Scots, had been a prisoner in England for eighteen years. A young nobleman, Anthony Babington, planned to free her and to kill Queen Elizabeth. They wrote to each other in code, and the letters went in and out of her house hidden in beer barrels.

They felt safe, so they wrote everything down. But Gilbert Gifford, the man who had set up the barrels, secretly worked for Elizabeth's spymaster, Francis Walsingham. Each letter was opened and copied by Thomas Phelippes, who counted the signs, just as in the film about Caesar, and then sealed again and sent on.

{{film Queen}}

When Mary agreed to the plan, Phelippes added a few lines of his own at the end, in her code, asking for the names of the men who would do it. That forged note still exists. It's in the photo in this box.

Babington was caught in August. In September he and thirteen others were executed. At her trial Mary asked to see her letters, and the court had only copies. Elizabeth hesitated for months, then signed. Mary was beheaded on 8 February 1587. Sixteen years later Elizabeth died without a child, and the next king of England was Mary's son, James. **A weak code is worse than none, because it makes you careless.**

{{photo postscript | The forged postscript of 1586: the coded lines above, the key to the code below}}
{{end}}

{{yt sMOZf4GN3oc | Caesar, and why counting letters beats him}}

# vigenere | A word as the key
If one shift is too easy, use several. In the **Vigenère** cipher the key is a word, and each of its letters is a shift: A is 0, B is 1, C is 2.

| Message | m | e | e | t | m | e |
|---|---|---|---|---|---|---|
| Key | C | A | B | C | A | B |
| Shift | 2 | 0 | 1 | 2 | 0 | 1 |
| Code | o | e | f | v | m | f |

Look at the two e's in *meet*. One stayed e, the other became f. So counting letters doesn't work any more, and for three hundred years people called this cipher unbreakable.

It isn't. The key repeats. With key length three, every third letter was moved by the same amount, so letters 1, 4, 7 and so on are a plain Caesar. Find the length, cut the text into that many piles, and break each pile by counting.

{{ask Decode `ehbk` with the key CAB. | Go back 2, 0, 1, 2: `c`, `h`, `a`, `i`. If it comes out as noise, you have the wrong key or the wrong cipher.}}

{{yt SkJcmCaHqS0 | Two minutes, one example}}

# pad | XOR and the perfect code
There is one code nobody can break. Not with a faster computer, not ever. It needs a random key as long as the message, and it uses the simplest question a computer can ask: **are these two different?** That question is called XOR.

{{film Pad}}

XOR with the key locks. XOR with the same key again opens. On the practice machine:

```run 15-codes/d
$ python3 xor.py first.bin key.bin
the boat leaves at nine tonight
$ python3 xor.py first.bin second.bin
…
```

The second line used no key at all. Two messages locked with one key, mixed with each other, and the key disappears. Guess a piece of one message and the matching piece of the other falls out.

{{case gardner | 35,000 pages printed twice}}
Soviet spies used exactly this kind of code, with key pages that were used once and burned. Then Germany marched on Moscow, everything had to go fast, and the factory printed about 35,000 key pages *twice*.

Nobody was supposed to notice. But in February 1943 Gene Grabeel, a young schoolteacher from Virginia, began to sort messages that nobody could read. That autumn her colleague Richard Hallock compared thousands of them and found pairs that had been locked with the same key. Meredith Gardner, who learned languages the way others collect stamps, rebuilt the Soviet code book word by word without ever having seen it. In December 1946 he read a list of names: the scientists who had built the atomic bomb.

{{film Reused}}

With Robert Lamphere of the FBI he followed the clues to Klaus Fuchs, a physicist, who confessed in 1950. From there the trail led to Julius and Ethel Rosenberg. Both were executed in 1953. Whether she was a spy is argued about to this day.

Moscow had known for a long time. William Weisband, who worked in the same office, and Kim Philby, a British guest, had told them. It didn't help: the old messages had been sent, and nobody could take them back. The project was called Venona and ran until 1980. About 3,000 messages were read, at least in part. **Never use a key twice.**

{{photo gardner | Meredith Gardner, far left, with other codebreakers}}
{{end}}

{{ask A file was XORed with one single byte. How do you break it? | Try all 256. Only one of them gives readable text. A short key is just a small Caesar wheel.}}

{{yt FlIG3TvQCBQ | Why the one-time pad is perfect, in three minutes}}
{{yt VPw9vPN-3ac | XOR drawn as a circuit}}

# hash | Fingerprints
A **hash** is not a code for a message. Nothing can be read back out of it. It's a fingerprint: the same text always gives the same one, and a tiny change gives a completely different one.

{{film Hash}}

Type something, then change one letter:

{{demo hash}}

What is it good for? Checking that two things are equal without looking at them. A download arrived whole. A file wasn't changed. And a password is right: a good website never stores your password, only its hash.

So how do people break stolen hashes? Not backwards. Forwards: guess a word, hash it, compare.

```run 15-codes/c
$ echo -n kite | md5sum | cut -c1-32
4781ac9273d3335229ca90e8e00a1c71
$ grep 4781ac9273d3335229ca90e8e00a1c71 stolen-list.txt
asha 4781ac9273d3335229ca90e8e00a1c71
kabir 4781ac9273d3335229ca90e8e00a1c71
```

It isn't only a classroom example. In June 2012 about 6.5 million password hashes from LinkedIn turned up on the internet. Most were guessed quickly.

Look at the list again: one guess, two people. **Salt** stops that. It's a few random letters, different for each person, added to the password before it is hashed. Now each guess has to be made again for everybody. LinkedIn had used none. And because MD5 and SHA-256 are built to be fast, real websites use slow ones made for passwords, such as Argon2id. For you, the lesson is shorter: a long password you use in only one place.

| | Encoding | Encryption | Hash |
|---|---|---|---|
| For example | Base64, hex | Caesar, AES | MD5, SHA-256 |
| Turn it back? | anybody can | only with the key | nobody can |
| What it's for | carrying data safely | keeping a secret | comparing |
| How it's beaten | just decode it | the key, or a mistake with it | guess and compare |

{{ask You see 32 signs, all 0-9 and a-f. What is it probably? | An MD5 hash: 128 bits, 32 hex signs. 64 signs would be SHA-256.}}

{{yt 8ZtInClXe1Q | Tom Scott gets angrier at every bad way to store a password}}
{{yt b4b8ktEV4Bg | What makes a hash a good one}}
