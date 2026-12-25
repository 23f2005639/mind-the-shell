title: Get your own machine
lede: A small Linux computer inside your computer, with every exercise from these notes in it and the Night Canteen next door. It is free, takes about fifteen minutes the first time, and nothing you do in it can hurt your laptop.

# plan | What you are about to do
The machine is a **container**: a sealed box with a complete Ubuntu Linux inside. A free program called **Docker** runs the box. So there are only three steps, and only the first is different for each system:

1. Install Docker.
2. Download the box's building plan from GitHub.
3. Type `./start.sh`.

You need about 2 GB of free disk space, 4 GB of memory and an internet connection for the first start. After that it works offline.

Pick your system: [Windows](#windows), [Mac](#mac) or [Linux](#linux).

# windows | Windows 10 and 11
Windows can run a real Linux beside itself. This is called **WSL**, it comes from Microsoft, and it's the best thing that ever happened to Windows.

**1. Switch it on.** Open the Start menu, type `PowerShell`, right-click it, choose *Run as administrator*, and type:

```sh
wsl --install
```

Restart the computer when it asks you to.

**2. Open Ubuntu.** After the restart, open *Ubuntu* from the Start menu. The first time takes a minute. It asks for a user name (small letters, no spaces) and a password. The password doesn't show while you type. That's normal. Remember it.

**3. Install Docker, in the Ubuntu window:**

```sh
sudo apt update
sudo apt install -y docker.io docker-buildx git
sudo usermod -aG docker $USER
sudo service docker start
```

`sudo` means "as the boss of this machine", so it asks for the password you just made. The third line allows you to use Docker. It counts from the next window on, so **close Ubuntu and open it again**.

**4. Get the machine and start it:**

```sh
git clone https://github.com/23f2005639/mind-the-shell.git
cd mind-the-shell
./start.sh
```

Now go on to [the first five minutes](#first).

{{ask I already have Docker Desktop on Windows. | Then leave out step 3. Open Docker Desktop, go to Settings, Resources, WSL integration, and switch on Ubuntu. Don't install both: they get in each other's way.}}

{{yt vxTW22y8zV8 | WSL, installed in two minutes, then twenty minutes of what else it can do}}

# mac | Mac
**1. Install Docker Desktop.** Click the Apple menu, *About This Mac*, and look at the chip: *Apple M*-something, or *Intel*. Download [Docker Desktop for Mac](https://docs.docker.com/desktop/setup/install/mac-install/) for that chip, drag it into Applications, open it, and accept the terms. Wait until it says that the engine is running.

**2. Open the Terminal.** Press `Cmd`+`Space`, type `Terminal`, press Enter.

**3. Get the machine and start it:**

```sh
git clone https://github.com/23f2005639/mind-the-shell.git
cd mind-the-shell
./start.sh
```

If your Mac says it needs the *command line developer tools* for `git`, click Install, wait, and type the lines again.

Next time, open Docker Desktop first.

# linux | Linux
You're nearly there already. On **Ubuntu, Mint or Debian**:

```sh
sudo apt update
sudo apt install -y docker.io docker-buildx git
```

On **Fedora**: `sudo dnf install -y moby-engine docker-buildx git`. On **Arch**: `sudo pacman -S docker docker-buildx git`.

Then, on all of them:

```sh
sudo systemctl enable --now docker
sudo usermod -aG docker $USER
```

Log out of your desktop and in again, so that the second line counts. Then:

```sh
git clone https://github.com/23f2005639/mind-the-shell.git
cd mind-the-shell
./start.sh
```

# first | The first five minutes
The first start builds the machine, which takes a few minutes. Then the prompt changes to `student@practice`. You're inside.

```run .
$ ls
college
downloads
hunt
library
session
welcome.txt
$ cat welcome.txt
Welcome! You just opened a file on a Linux machine.
This whole machine is yours. Nobody else is using it.
```

Open **http://localhost:8080** in your normal browser. That's the Night Canteen, for [the Web part](web.html).

Every topic has a folder in `~/session`, and each has a `try.txt` with small tasks. Whenever a block in the notes has a folder name on top, that's where to stand:

```sh
cd ~/session/09-pipes/a
cat try.txt
```

| You want | Type |
|---|---|
| to leave | `exit` |
| to come back | `./start.sh` |
| fresh files, because you broke something | `reset-files` (inside) |
| a completely new machine | `./start.sh fresh` |
| to switch it off | `./start.sh stop` |
| to delete it all | `./start.sh remove` |

And when you've had enough of lessons: `cd ~/hunt`, then `cat start-here.txt`. Somebody stole a samosa.

# trouble | When it doesn't work
| It says | Do this |
|---|---|
| `permission denied` and `docker.sock` | `sudo usermod -aG docker $USER`, then close the window and open a new one. On Linux: log out and in. |
| Docker isn't running | Mac: open Docker Desktop. Windows and Linux: `sudo service docker start`. |
| `port is already allocated` | Another program uses that door. Take others: `WEB=8090 SSH=2230 ./start.sh` |
| `0x80370102`, or something about virtualization | Your computer's virtualization is switched off. Restart into the BIOS (often `F2` or `Del`) and switch on *Virtualization*, *VT-x* or *SVM*. |
| `wsl --install` only prints help | WSL is there already. Type `wsl --install -d Ubuntu`. |
| Stuck at 0.0% | `wsl --install --web-download -d Ubuntu` |
| `./start.sh: not found` | You're in the wrong folder: `cd ~/mind-the-shell` |

**Your laptop can't run it?** The small tools in these notes work in every browser, also on a phone. For real Linux with nothing to install but `ssh`, play [OverTheWire Bandit](https://overthewire.org/wargames/bandit/). And if your teacher opens a shared machine, you get an address, a door number and a password. Then [one line](linux.html#ssh) is all you need.

<p class="mind">Mind the gap: the Night Canteen is broken on purpose. <code>start.sh</code> makes sure only your own computer can reach it. Leave it that way, and don't put it on the internet.</p>
