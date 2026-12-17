FROM ubuntu:22.04

LABEL maintainer="Blume Corporation — ctOS DevCloud"

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    openssh-server \
    curl \
    wget \
    net-tools \
    iputils-ping \
    docker.io \
    python3 \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /var/run/sshd

RUN sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin no/' /etc/ssh/sshd_config
RUN echo 'PasswordAuthentication yes' >> /etc/ssh/sshd_config

RUN printf '\n\
  ██████╗████████╗ ██████╗ ███████╗\n\
 ██╔════╝╚══██╔══╝██╔═══██╗██╔════╝\n\
 ██║        ██║   ██║   ██║███████╗ \n\
 ██║        ██║   ██║   ██║╚════██║ \n\
 ╚██████╗   ██║   ╚██████╔╝███████║ \n\
  ╚═════╝   ╚═╝    ╚═════╝ ╚══════╝ \n\
\n\
 Blume Corporation — ctOS DevCloud\n\
 Authorised access only.\n\
 All activity is monitored and logged.\n\
' > /etc/motd

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 22
CMD ["/entrypoint.sh"]
