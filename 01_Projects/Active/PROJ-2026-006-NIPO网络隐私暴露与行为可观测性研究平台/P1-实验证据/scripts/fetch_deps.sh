#!/usr/bin/env bash
set -u
D=/opt/data/cache/scratch/nipo_tools2
mkdir -p "$D/debs" "$D/root"
cd "$D/debs"
BASE=https://mirrors.aliyun.com/debian/pool/main

fetch() {
  local dir="$1" pat="$2"
  local url="$BASE/$dir/"
  local deb
  deb=$(curl -fsSL "$url" 2>/dev/null \
    | grep -oE 'href="[^"]+_amd64\.deb"' \
    | sed -E 's/^href="([^"]+)"$/\1/' \
    | grep -v -- '-dev_' \
    | grep -F "$pat" | sort -V | tail -1 \
    | sed 's/&#43;/+/g')
  if [ -z "$deb" ]; then echo "MISS  $dir  $pat"; return 1; fi
  if curl -fsSL -O "${url}${deb}"; then
    dpkg-deb -x "$deb" "$D/root" && echo "OK    $deb"
  else
    echo "FAIL  $deb"; return 1
  fi
}

fetch c/c-ares      libcares2_
fetch libg/libgcrypt20 libgcrypt20_
fetch l/lua5.4      liblua5.4-0_
fetch libn/libnl3   libnl-3-200_
fetch libn/libnl3   libnl-route-3-200_
fetch libp/libpcap  libpcap0.8t64_
fetch libs/libsmi   libsmi2t64_ || fetch libs/libsmi   libsmi2_
fetch s/snappy      libsnappy1v5_
fetch libg/libgpg-error libgpg-error0_

echo '=== 剩余缺失库 ==='
LD_LIBRARY_PATH="$D/root/usr/lib/x86_64-linux-gnu" ldd "$D/root/usr/bin/tshark" 2>&1 | grep 'not found' | sort -u || true
echo '=== tshark -v ==='
LD_LIBRARY_PATH="$D/root/usr/lib/x86_64-linux-gnu" "$D/root/usr/bin/tshark" -v 2>&1 | head -6
