# Lightweight dev environment with Docker-in-Docker (Alpine based).
#
# Build: docker build -t dev-env .
# Run:   docker run --rm -it --privileged -v "$PWD":/workspace -v dev-env-docker:/var/lib/docker dev-env
FROM docker:29-dind

RUN apk add --no-cache \
      # shell
      bash bash-completion less ncurses tmux vim \
      # network
      bind-tools ca-certificates curl iproute2 iputils netcat-openbsd \
      openssh-client openssl rsync socat wget \
      # GNU versions of the BusyBox tools
      coreutils diffutils findutils gawk grep procps-ng sed tar util-linux \
      # files and archives
      file gzip patch tree unzip xz zip \
      # development
      git jq make \
      # misc
      htop lsof strace tini tzdata

# Starts dockerd in the background, waits for it, then runs the given command.
# It listens on the unix socket only, so no unauthenticated TCP port is opened.
COPY --chmod=755 <<'SCRIPT' /usr/local/bin/dev-entrypoint.sh
#!/bin/bash
set -euo pipefail

if [[ "${START_DOCKER:-true}" == "true" ]]; then
  log=/var/log/dockerd.log
  rm -f /var/run/docker.pid
  # setsid keeps Ctrl+C in the shell from stopping the daemon
  setsid dockerd-entrypoint.sh dockerd --host=unix:///var/run/docker.sock >"$log" 2>&1 &
  pid=$!

  for ((i = 0; i < 60; i++)); do
    docker info >/dev/null 2>&1 && break
    kill -0 "$pid" 2>/dev/null || break
    sleep 0.5
  done

  if ! docker info >/dev/null 2>&1; then
    echo "warning: dockerd did not start (did you pass --privileged?). See $log" >&2
    tail -n 5 "$log" >&2
  fi
fi

exec "$@"
SCRIPT

ENV SHELL=/bin/bash \
    EDITOR=vim \
    DOCKER_HOST=unix:///var/run/docker.sock \
    DOCKER_TLS_CERTDIR=

WORKDIR /workspace

ENTRYPOINT ["tini", "-g", "--", "dev-entrypoint.sh"]
CMD ["bash"]
