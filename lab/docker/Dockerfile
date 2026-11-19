# ctf-lab: challenge runner for the CTF workspace.
# Build on dockerhost (never on the Mac). Tag: ctf-lab:latest
#   docker build --build-arg BASE=binexp-lab:latest -t ctf-lab:latest C:\ctf-lab\docker
# BASE defaults to ubuntu:22.04, but the host's Docker credential helper blocks pulls over SSH,
# so the build uses the local binexp-lab image (Ubuntu 22.04, gdb 12.1). Packages are installed idempotently.
ARG BASE=ubuntu:22.04
FROM ${BASE}

ENV DEBIAN_FRONTEND=noninteractive
RUN dpkg --add-architecture i386 && apt-get update && apt-get install -y --no-install-recommends \
    gdb gdbserver gcc gcc-multilib g++-multilib make binutils file strace ltrace \
    python3 python3-dev python3-pip python3-venv git curl ca-certificates \
    netcat-openbsd socat patchelf nasm xxd vim libc6-dbg:i386 \
    && rm -rf /var/lib/apt/lists/*

# pwndbg: its own setup script installs the gdb-side pieces.
RUN rm -rf /opt/pwndbg && git clone --depth 1 https://github.com/pwndbg/pwndbg /opt/pwndbg \
    && cd /opt/pwndbg && ./setup.sh

# Exploit tooling in a venv so it stays isolated.
RUN python3 -m venv /opt/pwn && /opt/pwn/bin/pip install --no-cache-dir pwntools ropper ROPgadget
ENV PATH="/opt/pwn/bin:${PATH}"

WORKDIR /work
CMD ["/bin/bash"]
