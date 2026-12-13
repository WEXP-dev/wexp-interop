#!/usr/bin/env bash
# Optional Linux x86_64 setup for the recorded Debian 13 environment. No root required.
set -euo pipefail
test "$(uname -sm)" = "Linux x86_64"
scripts="$(cd "$(dirname "$0")" && pwd)"
cache="$1"
mkdir -p "$cache"
cd "$cache"
for p in bash tar xz git jq shasum curl dpkg-deb sha256sum python3; do command -v "$p" >/dev/null; done
fetch(){
 local url=$1 path=$2 expected=$3
 if ! test -f "$path"; then
   curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' --retry 2 "$url" -o "$path"
 fi
 echo "$expected  $path" | sha256sum -c -
}
node_dist(){
 local file="node-v$1-linux-x64.tar.xz"
 fetch "https://nodejs.org/dist/v$1/$file" "$file" "$2"
 tar -xf "$file"
 echo "$3  node-v$1-linux-x64/bin/node" | sha256sum -c -
}
# Node 22 supplies the old npm 10.9.2 under the selected Node executable.
node_dist 22.16.0 f4cb75bb036f0d0eddf6b79d9596df1aaab9ddccd6a20bf489be5abe9467e84e 8142d37c6f2f372ef040419e7a111a6baf17df89f8078d02447d6c639ae20c1d
node_dist 24.11.1 60e3b0a8500819514aca603487c254298cd776de0698d3cd08f11dba5b8289a8 5796fd9700e83170bc7ddfdf7f18858c794a9f91cb39dd6f9e95060b292f2563
if [ "$#" -gt 1 ] && [ "$2" = "--also26" ]; then
 node_dist 26.13.1 5c063e46bab0fbc1c17cc445d7ff129cbdcd0471be6ed83b6ab864f8143bc864 d931c649850ffa7155b8ceffb400dc916ef325866e509cc52ae36e33e8fbb9a9
fi
deb(){
 fetch "https://snapshot.debian.org/file/$1" "$1.deb" "$2"
 dpkg-deb -x "$1.deb" usr-debs
}
deb e48c0bedf43859272e876aedf88c47ca0854160c 233d6d1f6ff00509cba554365e7cfb3be36db1dea57291eeb248f2c04d62719d
deb c2901db03d06065824f5cc05ad28f0423aa6ba90 9a5d0bc0c5fcdd11e8d70bf01ab444a10aebae7d90ea6e25f93ddc797b134dbc
deb ee849733171b5cc7cb16d1fcbee35668f2bc2b32 bfe8994fbd3d60b82b11819514e78e1537b7e67ac2f4e8eb3d517a3db838cbd8
mkdir -p util
ln -sfn ../usr-debs/usr/bin/busybox util/xxd
ln -sfn ../node-v22.16.0-linux-x64/bin/npm util/npm
cp "$scripts/use-env.in" use-env
