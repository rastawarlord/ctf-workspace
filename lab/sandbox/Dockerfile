# ctf-sandbox: runs malware samples inside a container, with no network.
# Build on dockerhost only (never on the Mac).
# Build:  docker build --build-arg BASE=binexp-lab:latest -t ctf-sandbox:local C:\ctf-sandbox
# BASE defaults to a local image because the host's Docker credential helper blocks
# pulls over SSH (same as lab/docker/Dockerfile for ctf-lab). Ubuntu 22.04 base.
# Runs as a non-root user. Use it only with the flags in the malware-analysis skill:
#   --network none --read-only --cap-drop ALL --security-opt no-new-privileges
# Not run against a real sample yet. Test with a harmless binary first.
ARG BASE=binexp-lab:latest
FROM ${BASE}

RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      gdb strace ltrace binutils file p7zip-full python3 qemu-user \
 && rm -rf /var/lib/apt/lists/*

# Unprivileged analyst user. No sudo, no setuid tools added.
RUN id analyst >/dev/null 2>&1 || useradd -u 10001 -m analyst
USER 10001
WORKDIR /work

# ARM samples (for example Linux.Mirai.B) run under qemu-user, not directly:
#   qemu-arm -L /usr/arm-linux-gnueabi ./sample
# qemu-user does not register binfmt here. Call it explicitly.
CMD ["/bin/bash"]
