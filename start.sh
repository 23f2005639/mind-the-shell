#!/usr/bin/env bash
# Mind the Shell: your own practice machine.
#   ./start.sh          make it (first time only, a few minutes), start it, and go inside
#   ./start.sh fresh    throw the machine away and start with a new one
#   ./start.sh stop     switch it off; your files stay
#   ./start.sh remove   delete the machine and everything that was downloaded for it
# Port already taken?   WEB=8090 SSH=2230 ./start.sh fresh
set -euo pipefail
cd "$(dirname "$0")"
name=mind-the-shell
say() { printf '\n  %s\n' "$@"; }

command -v docker > /dev/null || { say "Docker is not installed yet." "Follow the setup page for your system, then run ./start.sh again."; exit 1; }
if ! problem="$(docker info 2>&1 > /dev/null)"; then
  case "$problem" in
    *"permission denied"*) say "You may not use Docker yet. Run this once, then close the terminal and open a new one:" "  sudo usermod -aG docker \$USER" ;;
    *) say "Docker is installed, but it isn't running." "Mac: open the Docker app and wait until it says running." "Linux and Windows (Ubuntu window): sudo service docker start" ;;
  esac
  exit 1
fi

case "${1:-}" in
  stop) docker stop -t 2 $name > /dev/null 2>&1 || true; say "Switched off. ./start.sh brings it back."; exit ;;
  remove) docker rm -f $name > /dev/null 2>&1 || true; docker rmi $name > /dev/null 2>&1 || true; say "Removed."; exit ;;
  fresh) docker rm -f $name > /dev/null 2>&1 || true ;;
  "") ;;
  *) sed -n '2,8p' "$0"; exit 1 ;;
esac

if ! docker container inspect $name > /dev/null 2>&1; then
  docker image inspect $name > /dev/null 2>&1 && [ "${1:-}" != fresh ] || { say "Building your machine. The first time takes a few minutes."; docker build -q -t $name . > /dev/null; }
  # 127.0.0.1: only this computer can reach it. The practice website is broken on purpose.
  docker create --name $name --hostname practice --init --memory 512m --pids-limit 300 \
    -p "127.0.0.1:${WEB:-8080}:8080" -p "127.0.0.1:${SSH:-2222}:22" $name > /dev/null
fi
if ! problem="$(docker start $name 2>&1 > /dev/null)"; then
  docker rm -f $name > /dev/null 2>&1 || true
  say "It could not start: $problem" "If a port is already taken, choose others:  WEB=8090 SSH=2230 ./start.sh"; exit 1
fi
web="$(docker port $name 8080 | head -1)"
say "Practice website:  http://localhost:${web##*:}" "Leave the machine:  exit          Fresh files:  reset-files"
for _ in 1 2 3 4 5 6 7 8 9 10; do docker exec $name test -e /home/student/welcome.txt && break; sleep .5; done
[ -t 0 ] || exit 0   # started from a script: don't open a shell
exec docker exec -it -u student -w /home/student -e HOME=/home/student -e TERM="${TERM:-xterm}" $name bash -l
