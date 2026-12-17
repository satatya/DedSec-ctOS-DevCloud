#!/bin/bash
set -e

useradd -m -s /bin/bash "${BLUME_USER}"
echo "${BLUME_USER}:${BLUME_PASS}" | chpasswd

ssh-keygen -A

exec /usr/sbin/sshd -D
