#!/usr/bin/env bash
set -Eeuo pipefail

if [[ "${EUID}" -ne 0 ]]; then
    echo "Run this script as root: sudo bash $0" >&2
    exit 1
fi

if [[ ! -r /etc/os-release ]]; then
    echo "Cannot identify this operating system; expected Ubuntu." >&2
    exit 1
fi

# shellcheck disable=SC1091
. /etc/os-release
if [[ "${ID:-}" != "ubuntu" ]]; then
    echo "Unsupported operating system: ${PRETTY_NAME:-unknown}. This script supports Ubuntu." >&2
    exit 1
fi

export DEBIAN_FRONTEND=noninteractive

apt-get update
apt-get install -y --no-install-recommends \
    ca-certificates \
    git \
    nginx \
    python3 \
    python3-pip \
    python3-venv

systemctl enable --now nginx

echo
echo "EC2 prerequisites are installed."
echo "Python: $(python3 --version)"
echo "Git: $(git --version)"
echo "Nginx: $(nginx -v 2>&1)"
echo "Next: configure the backend virtual environment and MongoDB URI."
