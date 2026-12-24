# The practice machine: Ubuntu with the files of the notes in it, and the practice website on port 8080.
FROM ubuntu:24.04
# The stock image leaves out the manual pages and replaces `man`; learners need the real one.
RUN rm -f /etc/dpkg/dpkg.cfg.d/excludes \
 && apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      openssh-server man-db manpages file less nano tree unzip xxd binutils bsdextrautils procps curl tzdata \
      python3 python3-flask libimage-exiftool-perl figlet cowsay sl \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --reinstall coreutils findutils grep gzip bash \
 && rm -f /usr/bin/man && dpkg-divert --quiet --remove --rename /usr/bin/man \
 && rm -rf /var/lib/apt/lists/* /etc/ssh/ssh_host_* && mkdir -p /run/sshd
RUN printf '%s\n' 'AllowUsers student' 'PermitRootLogin no' 'DisableForwarding yes' > /etc/ssh/sshd_config.d/00-practice.conf
# student is you; canteen only runs the website, so a trick there does not touch your files
RUN useradd -u 3000 -m -s /bin/bash student && echo student:student | chpasswd && useradd -u 3001 -M -s /usr/sbin/nologin canteen
COPY web /srv/canteen
COPY machine/postcard.png machine/postcard.jpg machine/*.sh /opt/
RUN bash /opt/make-files.sh && bash /opt/make-session.sh && bash /opt/make-more.sh \
 && install -m 755 /opt/start-machine.sh /usr/local/bin/start-machine && rm /opt/*.sh /opt/postcard.* \
 && echo 'export PATH=$PATH:/usr/games LANG=C.UTF-8' > /etc/profile.d/practice.sh
EXPOSE 22 8080
CMD ["start-machine"]
