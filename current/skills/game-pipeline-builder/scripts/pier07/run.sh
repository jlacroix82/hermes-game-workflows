#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
umask 077
_lockdir=$HOME
engine="${GODOT:-$HOME/.local/bin/godot}"
export PYTHONUSERBASE="${PYTHONUSERBASE:-$HOME/.local}"
export PIER_CHROME="${PIER_CHROME:-$(find "$HOME/.cache/ms-playwright" -name chrome | sort | tail -1)}"
export PIER_OUTPUT="$(realpath -m "${PIER_OUTPUT:-$(mktemp -d)}")"
echo "$PIER_OUTPUT"
mkdir -p "$PIER_OUTPUT"
unset PYTHONOPTIMIZE PYTHONHOME PYTHONPATH VIRTUAL_ENV LD_LIBRARY_PATH PYTHONNOUSERSITE
export PATH="${PIER_BIN:-/usr/bin}:$PATH"
trap 'echo "Failed on line $LINENO. Inspect $PIER_OUTPUT" >&2' ERR
export HOME="$(mktemp -d)"
export XDG_CONFIG_HOME="$HOME/config" XDG_DATA_HOME="$HOME/data" XDG_CACHE_HOME="$HOME/cache"
mkdir "$HOME/project"
cp -- main.gd transport.gd assets_check.py harbor.py courier.py bridge.py remote.py verify.py webcheck.py project.godot pier.tscn "$HOME/project/"
cd "$HOME/project"
export PIER_MAIL="$HOME/mail"
mkdir "$PIER_MAIL"
exec 9>"$_lockdir/.pier07.lock"
flock -n 9
timeout 50 blender -t 3 -b --factory-startup --python-exit-code 1 -P courier.py >"$PIER_OUTPUT/blender.log" 2>&1
python3 harbor.py 33
timeout 55 python3 assets_check.py >"$PIER_OUTPUT/assets.log" 2>&1
tail -1 "$PIER_OUTPUT/assets.log"
timeout 55 "$engine" --headless --path . --import >"$PIER_OUTPUT/import.log" 2>&1
if grep 'ERROR:' "$PIER_OUTPUT/import.log"; then exit 1; fi
timeout 240 xvfb-run -a "$engine" --path . --audio-driver Dummy --rendering-driver vulkan >"$PIER_OUTPUT/gpu.log" 2>&1 &
gpu_pid=$!
cleanup(){
  rm -f -- "$PIER_MAIL/link"
  if kill -0 "$gpu_pid" 2>/dev/null; then
    python3 -c "import bridge;bridge.call(stop=True)" || kill "$gpu_pid"
    wait "$gpu_pid"
  else return 1; fi
}
trap cleanup EXIT
for i in $(seq 100); do [[ -f "$PIER_MAIL/ready" ]] && break; sleep .2; done
test -f "$PIER_MAIL/ready"
if [[ ${1:-} == serve ]]; then
  export PIER_TOKEN="$(python3 -c 'import secrets;print(secrets.token_urlsafe(24))')"
  printf 'http://127.0.0.1:18739/#%s\n' "$PIER_TOKEN" >"$PIER_MAIL/link"
  echo "Read $PIER_MAIL/link privately. Preview closes in three minutes."
  timeout 180 python3 remote.py || [[ $? == 124 ]]
  exit 0
fi
timeout 60 python3 verify.py
ffmpeg -v error -y -framerate 30 -i "$PIER_OUTPUT/frames/%03d.jpg" -frames:v 70 -c:v libx264 -threads 4 -pix_fmt yuv420p "$PIER_OUTPUT/replay.mp4"
timeout 40 python3 webcheck.py
trap - EXIT
cleanup
if grep 'ERROR:' "$PIER_OUTPUT/gpu.log"; then exit 1; fi
echo PASS
