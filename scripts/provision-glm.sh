#!/usr/bin/env bash
# Adapted from alesha-pro/tools, colab-g4-glm53/start.sh, f097202.
# Copyright (c) 2026 Alexey Fateev. See LICENSE-alesha.
set -euo pipefail
HF_REPO="$1"
MODEL_DIR="$2"
CTX="$3"
SPEC_MIN_P="$4"
TIER="$5"
IS_TTY="${6:-0}"
[ -n "${NO_COLOR:-}" ] && IS_TTY=0

if [ "$IS_TTY" -eq 1 ]; then
  C_RESET=$'\033[0m'
  C_BOLD=$'\033[1m'
  C_DIM=$'\033[2m'
  C_CYAN=$'\033[36m'
  C_GREEN=$'\033[32m'
  C_RED=$'\033[31m'
else
  C_RESET=""
  C_BOLD=""
  C_DIM=""
  C_CYAN=""
  C_GREEN=""
  C_RED=""
fi

cleanup_line() {
  [ "$IS_TTY" -eq 1 ] && printf '\r\033[K' || true
}
trap 'cleanup_line; exit 130' INT TERM

fmt_duration() {
  local s="${1:-0}"
  printf '%02d:%02d' $((s / 60)) $((s % 60))
}

step_header() {
  printf '\n%s[%s/6]%s %s%s%s\n' "$C_CYAN$C_BOLD" "$1" "$C_RESET" "$C_BOLD" "$2" "$C_RESET"
}

step_ok() {
  printf '  %s✓%s %s\n' "$C_GREEN" "$C_RESET" "$1"
}

fail_with_log() {
  local msg="$1"
  local logfile="$2"
  local lines="${3:-50}"
  cleanup_line
  printf '  %s✗ %s%s\n' "$C_RED" "$msg" "$C_RESET" >&2
  if [ -f "$logfile" ]; then
    printf 'Last %s lines of %s:\n' "$lines" "$logfile" >&2
    tail -n "$lines" "$logfile" >&2 || true
  fi
  exit 42
}

LAST_DURATION=0
run_with_spinner() {
  local label="$1"
  local logfile="$2"
  shift 2
  local t0=$SECONDS
  "$@" > "$logfile" 2>&1 &
  local pid=$!
  local frames=('⠋' '⠙' '⠹' '⠸' '⠼' '⠴' '⠦' '⠧' '⠇' '⠏')
  local idx=0
  if [ "$IS_TTY" -eq 1 ]; then
    while kill -0 "$pid" 2>/dev/null; do
      local elapsed=$((SECONDS - t0))
      printf '\r\033[K  %s%s%s %s %s%s%s' \
        "$C_CYAN" "${frames[$idx]}" "$C_RESET" \
        "$label" \
        "$C_DIM" "$(fmt_duration "$elapsed")" "$C_RESET"
      idx=$(( (idx + 1) % ${#frames[@]} ))
      sleep 0.15
    done
    printf '\r\033[K'
  else
    printf '  %s\n' "$label"
  fi
  local rc=0
  wait "$pid" || rc=$?
  LAST_DURATION=$((SECONDS - t0))
  return "$rc"
}

export PATH="/usr/local/cuda/bin:/usr/local/bin:/usr/bin:/bin:$PATH"

step_header 1 "Checking tools & Python dependencies"
install_deps() {
  if ! command -v ninja >/dev/null 2>&1 || ! command -v cmake >/dev/null 2>&1; then
    apt-get -qq update || return $?
    apt-get -qq install -y ninja-build cmake build-essential || return $?
  fi
  if ! python3 -c "import numpy, huggingface_hub, jinja2, regex, yaml, tqdm, requests, PIL, psutil, jsonschema" 2>/dev/null; then
    python3 -m pip -q install numpy huggingface_hub jinja2 regex pyyaml tqdm requests pillow psutil "jsonschema>=4.18,<5"
  fi
}
if command -v ninja >/dev/null 2>&1 && command -v cmake >/dev/null 2>&1 && \
   python3 -c "import numpy, huggingface_hub, jinja2, regex, yaml, tqdm, requests, PIL, psutil, jsonschema" 2>/dev/null; then
  step_ok "Cached"
else
  run_with_spinner "Installing build tools & Python packages..." /content/maya-deps.log install_deps || \
    fail_with_log "Failed to install tools/dependencies." /content/maya-deps.log 50
  step_ok "Dependencies ready in $(fmt_duration "$LAST_DURATION")"
fi

# G4 (RTX PRO 6000) is sm_120; A100 is sm_80 and H100 sm_90. Build for the card this VM actually has.
CUDA_ARCH="$( (nvidia-smi --query-gpu=compute_cap --format=csv,noheader 2>/dev/null || true) | head -n1 | tr -d '. ')"
[ -n "$CUDA_ARCH" ] || CUDA_ARCH=120
step_header 2 "Building Project Maya (CUDA sm_${CUDA_ARCH})"
cd /content
if [ ! -e /content/project-maya ]; then
  run_with_spinner "Cloning Project Maya..." /content/maya-build.log \
    git clone --depth 1 --branch v1.1.74 https://github.com/mw00/project-maya.git /content/project-maya || \
    fail_with_log "Failed to clone Project Maya." /content/maya-build.log 50
fi
cd /content/project-maya
if [ "$(git rev-parse HEAD 2>/dev/null)" != "e8d4f297f434091082e4d297ea78dea0c7be3f57" ]; then
  printf '%s\n' 'Expected Project Maya v1.1.74 in /content/project-maya. Use a fresh runtime or move the existing checkout aside.' >&2
  exit 42
fi

build_maya() {
  python3 -c 'import setup as S; S.get_llama_cpp()' || return $?
  cmake -G Ninja -S . -B build \
    -DCMAKE_BUILD_TYPE=Release \
    -DSTRATA_ENABLE_CUDA=ON \
    -DCMAKE_CUDA_ARCHITECTURES="${CUDA_ARCH}" \
    -DSTRATA_NATIVE_EXPERTS=ON \
    -DSTRATA_BUILD_TESTS=OFF \
    -DCMAKE_CUDA_COMPILER=/usr/local/cuda/bin/nvcc \
    -DCUDAToolkit_ROOT=/usr/local/cuda \
    -DSTRATA_GGML_DIR=/content/project-maya/third_party/llama.cpp || return $?
  cmake --build build --target maya -j 24
}

if [ -x /content/project-maya/build/maya ]; then
  step_ok "Cached"
else
  run_with_spinner "Building Maya (CUDA sm_${CUDA_ARCH})..." /content/maya-build.log build_maya || \
    fail_with_log "Project Maya build failed." /content/maya-build.log 50
  step_ok "Built in $(fmt_duration "$LAST_DURATION")"
fi

step_header 3 "Downloading DFlash2 drafter (665 MiB) & ${HF_REPO}"
mkdir -p /content/models/dflash2 "/content/models/${MODEL_DIR}"

need_dflash=0
need_model=0
drafter=/content/models/dflash2/GLM-5.3-Flash-DFlash2-Q4_K_M.gguf
drafter_sha=f4158ffb805b26c4fe439669c2009908a80ea89e1576ecea4d03eaded18f017c
valid_drafter() {
  [ -f "$1" ] && printf '%s  %s\n' "$drafter_sha" "$1" | sha256sum --check --status
}
valid_drafter "$drafter" || need_dflash=1
model_path="/content/models/${MODEL_DIR}"
has_pack_files() {
  local artifact
  for artifact in maya-exl3.gguf pack/dense.bin pack/exl3.txt pack/index.txt pack/native_experts.txt pack/tokenizer/vocab.json; do
    [ -s "$model_path/$artifact" ] || return 1
  done
  # The pack reads expert weights directly from the original snapshot shards.
  local tag _index shard
  while read -r tag _index shard; do
    if [ "$tag" = file ] && [ ! -s "$model_path/$shard" ]; then
      return 1
    fi
  done < "$model_path/pack/exl3.txt"
}
if [ ! -f "$model_path/pack/.packed_ok" ] || ! has_pack_files; then
  need_model=1
fi

download_dflash() {
  local tmp="${drafter}.tmp"
  curl -fSL --retry 3 -o "$tmp" \
    "https://huggingface.co/Anbeeld/GLM-5.3-Flash-DFlash2-GGUF/resolve/f3569acb7f9cee95e66d24442d75536eb00ab842/GLM-5.3-Flash-DFlash2-Q4_K_M.gguf" || return $?
  if ! valid_drafter "$tmp"; then
    echo "DFlash2 checksum mismatch. Retry the pinned download." >&2
    return 1
  fi
  mv -f "$tmp" "$drafter"
}

if [ "$need_dflash" -eq 0 ] && [ "$need_model" -eq 0 ]; then
  step_ok "Cached"
else
  if [ "$need_dflash" -eq 1 ]; then
    run_with_spinner "Downloading DFlash2 drafter (665 MiB)..." /content/maya-dflash.log download_dflash || \
      fail_with_log "Failed to download DFlash2 drafter." /content/maya-dflash.log 50
    step_ok "DFlash2 drafter downloaded in $(fmt_duration "$LAST_DURATION")"
  else
    step_ok "DFlash2 drafter cached"
  fi

  if [ "$need_model" -eq 1 ]; then
    dl_t0=$SECONDS
    printf '  %s▸%s Downloading %s -> /content/models/%s\n' "$C_CYAN" "$C_RESET" "$HF_REPO" "$MODEL_DIR"
    env HF_XET_HIGH_PERFORMANCE=1 python3 - "$HF_REPO" "/content/models/${MODEL_DIR}" "$IS_TTY" 2>&1 <<'PY' | tee /content/maya-model.log || fail_with_log "Model snapshot download failed. Check network access and free disk space." /content/maya-model.log 25
import inspect, os, sys

repo, dst, is_tty = sys.argv[1], sys.argv[2], sys.argv[3] == "1"
if not is_tty:
    os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"

from huggingface_hub import snapshot_download

kwargs = {"repo_id": repo, "revision": "d6eb7f518c1a183f09bc677c1864b5a888625e27", "local_dir": dst, "max_workers": 8}
if is_tty:
    try:
        from huggingface_hub.utils import tqdm as hf_tqdm

        class LiveTqdm(hf_tqdm):
            def __init__(self, *args, **kw):
                if kw.get("disable") is None:
                    kw["disable"] = False
                super().__init__(*args, **kw)

        if "tqdm_class" in inspect.signature(snapshot_download).parameters:
            kwargs["tqdm_class"] = LiveTqdm
    except Exception:
        pass

snapshot_download(**kwargs)
PY
    step_ok "Model weights downloaded in $(fmt_duration "$((SECONDS - dl_t0))")"
  fi
fi

step_header 4 "Packing EXL3 weights (zero-copy)"
if [ "$need_model" -eq 0 ]; then
  step_ok "Cached"
else
  rm -rf "/content/models/${MODEL_DIR}/pack"
  run_with_spinner "Packing EXL3 weights..." /content/maya-pack.log \
    python3 /content/project-maya/tools/exl3_pack.py --model "/content/models/${MODEL_DIR}" || \
    fail_with_log "Failed to pack EXL3 weights." /content/maya-pack.log 50
  has_pack_files || fail_with_log "Pack is missing tokenizer, index or weight files." /content/maya-pack.log 40
  touch "$model_path/pack/.packed_ok"
  step_ok "Packed in $(fmt_duration "$LAST_DURATION")"
fi

step_header 5 "Writing Maya server config"
python3 - "$MODEL_DIR" "$CTX" "$SPEC_MIN_P" "$TIER" <<'PY'
import sys, json
model_dir, ctx, spec_p, tier = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
pack = f"/content/models/{model_dir}/pack"

args = [
    "--glm-pack", pack,
    "--max-context", str(ctx),
    "--vram-reserve-mib", "200",
    "--glm-ram-resident",
    "--dflash", "/content/models/dflash2/GLM-5.3-Flash-DFlash2-Q4_K_M.gguf",
    "--spec-min-p", spec_p,
]
if ctx <= 131072:
    args += ["--kv", "k8v4"]
else:
    # k8v4 cannot be combined with --kv-resident; use int8 KV streaming for 262K+
    args += ["--kv", "int8", "--kv-resident", "20480"]

cfg = {
    "log": "/content/maya-engine.log",
    "exe": "/content/project-maya/build/maya",
    "pack": pack,
    "tokenizer": f"{pack}/tokenizer",
    "model": f"glm-5.3-flash-uncensored-{tier}bpw",
    "model_name": f"glm-5.3-flash-uncensored-{tier}bpw",
    "host": "127.0.0.1",
    "port": 8090,
    "max_context": ctx,
    "args": args,
    "env": {
        "CUDA_DEVICE_ORDER": "PCI_BUS_ID",
        "CUDA_VISIBLE_DEVICES": "0",
        "MAYA_GLM_PCIE_SHARE": "0.00",
        "MAYA_GLM_CPU_LANE": "18",
        "MAYA_GLM_NGRAM_DRAFT": "1",
        "MAYA_GLM_DSA_GRAPHS": "1",
    },
}
with open("/content/maya-glm53.json", "w") as f:
    json.dump(cfg, f, indent=2)
PY
if [ "$CTX" -le 131072 ]; then
  KV_DESC="k8v4"
else
  KV_DESC="int8 (kv_resident=20480)"
fi
step_ok "Config ready: ${KV_DESC}, DFlash2, spec_min_p=${SPEC_MIN_P}, CPU_LANE=18, DSA_GRAPHS=1"

step_header 6 "Loading GLM-5.3-Flash (${TIER} bpw) into 96 GB VRAM"

if curl -s --max-time 2 -o /dev/null http://127.0.0.1:8090/; then
  printf '%s\n' 'Port 8090 already serves HTTP. Stop the existing server before starting Maya.' >&2
  exit 42
fi
: > /content/maya-engine.log
nohup python3 /content/project-maya/serve/server.py \
  --engine maya \
  --config /content/maya-glm53.json \
  --host 127.0.0.1 \
  --port 8090 \
  > /content/maya-server.log 2>&1 < /dev/null &
srv_pid=$!

ready=0
t0=$SECONDS
last_probe=-1
last_log=0
frames=('⠋' '⠙' '⠹' '⠸' '⠼' '⠴' '⠦' '⠧' '⠇' '⠏')
idx=0

if [ "$IS_TTY" -eq 0 ]; then
  printf '  Waiting for model load (cold ~3-5 min first time, ~25s warm)...\n'
fi

while true; do
  elapsed=$((SECONDS - t0))
  if ! kill -0 "$srv_pid" 2>/dev/null; then
    tail -n 30 /content/maya-engine.log >&2
    fail_with_log "Maya server exited unexpectedly during load." /content/maya-server.log 40
  fi
  if [ "$elapsed" -ge 540 ]; then
    break
  fi
  if [ "$last_probe" -lt 0 ] || [ $((elapsed - last_probe)) -ge 2 ]; then
    last_probe=$elapsed
    if curl -sf --max-time 3 http://127.0.0.1:8090/v1/models >/dev/null 2>&1; then
      ready=1
      break
    fi
  fi
  if [ "$IS_TTY" -eq 1 ]; then
    printf '\r\033[K  %s%s%s Loading model into VRAM... %s%s%s' \
      "$C_CYAN" "${frames[$idx]}" "$C_RESET" \
      "$C_DIM" "$(fmt_duration "$elapsed")" "$C_RESET"
    idx=$(( (idx + 1) % ${#frames[@]} ))
    sleep 0.2
  else
    if [ "$elapsed" -gt 0 ] && [ $((elapsed / 30)) -gt "$last_log" ]; then
      last_log=$((elapsed / 30))
      printf '  still loading... (%s)\n' "$(fmt_duration "$elapsed")"
    fi
    sleep 2
  fi
done

cleanup_line
if [ "$ready" -ne 1 ]; then
  kill "$srv_pid" 2>/dev/null || true
  tail -n 30 /content/maya-engine.log >&2
  fail_with_log "Maya server did not become ready within 540s." /content/maya-server.log 40
fi
step_ok "Model ready in $(fmt_duration "$((SECONDS - t0))")"
