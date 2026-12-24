#!/bin/sh
# What runs when the practice machine starts: your files (first time only), the website, and ssh.
ssh-keygen -A > /dev/null
[ -e /home/student/welcome.txt ] || setpriv --reuid=3000 --regid=3000 --clear-groups cp -r --preserve=timestamps /opt/home/. /home/student/
setpriv --reuid=3000 --regid=3000 --clear-groups env HOME=/home/student bash /opt/session/start || true
cd /srv/canteen && setpriv --reuid=3001 --regid=3001 --clear-groups python3 app.py > /tmp/canteen.log 2>&1 &
exec /usr/sbin/sshd -D -e
