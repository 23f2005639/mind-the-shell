title: The Codes line
lede: Some codes hide a message, some only spell it differently, and one kind can't be undone by anybody. Knowing which is which is half of breaking them.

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

{{ask Decode `ncqt` with the key CAB. | Go back 2, 0, 1, 2: `l`, `c`, `p`, `r`. That isn't a word, and that's a lesson too: if it comes out as noise, you have the wrong key or the wrong cipher.}}

{{yt SkJcmCaHqS0 | Two minutes, one example}}

# pad | XOR and the perfect code
There is one code nobody can break. Not with a faster computer, not ever. It needs a random key as long as the message, and it uses the simplest question a computer can ask: **are these two different?** That question is called XOR.

{{film Pad}}

XOR with the key locks. XOR with the same key again opens. In your machine:

```run 15-codes/d
$ python3 xor.py first.bin key.bin
the boat leaves at nine tonight
$ python3 xor.py first.bin second.bin
…
```

The second line used no key at all. Two messages locked with one key, mixed with each other, and the key disappears. Guess a piece of one message and the matching piece of the other falls out.

It really happened. During the Second World War, some Soviet key pages were printed twice. American codebreakers noticed, and in a project called Venona they worked on those messages until 1980.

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

One guess, two people. **Salt**, a few random letters per person, stops that: now each guess has to be made again for everybody. And because MD5 and SHA-256 are built to be fast, real websites use slow ones made for passwords, such as Argon2id. For you, the lesson is shorter: a long password you use in only one place.

| | Encoding | Encryption | Hash |
|---|---|---|---|
| For example | Base64, hex | Caesar, AES | MD5, SHA-256 |
| Turn it back? | anybody can | only with the key | nobody can |
| What it's for | carrying data safely | keeping a secret | comparing |
| How it's beaten | just decode it | the key, or a mistake with it | guess and compare |

{{ask You see 32 signs, all 0-9 and a-f. What is it probably? | An MD5 hash: 128 bits, 32 hex signs. 64 signs would be SHA-256.}}

{{yt 8ZtInClXe1Q | Tom Scott gets angrier at every bad way to store a password}}
{{yt b4b8ktEV4Bg | What makes a hash a good one}}
