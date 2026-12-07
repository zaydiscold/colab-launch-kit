#!/usr/bin/env bash
# Exercise provisioning helpers without Colab, CUDA, model downloads or root.
# The sourced functions use the variables and command shims declared below.
# shellcheck disable=SC1090,SC2034,SC2329
set -euo pipefail
script="$(cd "$(dirname "$0")/.." && pwd)/scripts/provision-glm.sh"
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
for helper in valid_drafter download_dflash build_maya has_pack_files run_with_spinner; do
  source <(sed -n "/^${helper}() {$/,/^}$/p" "$script")
done

IS_TTY=0
drafter="$scratch/drafter"
drafter_sha=$(printf complete | shasum -a 256 | awk '{print $1}')
# Some shasum versions lack --status. Use a portable shim in this local test.
sha256sum() { shasum -a 256 --check >/dev/null 2>&1; }
curl() { printf partial > "$drafter.tmp"; return 18; }
if run_with_spinner download "$scratch/log" download_dflash; then exit 1; else rc=$?; fi
[[ "$rc" == 18 && ! -e "$drafter" ]]
curl() { printf truncated > "$drafter.tmp"; }
if run_with_spinner download "$scratch/log" download_dflash; then exit 1; fi
[[ ! -e "$drafter" ]]
grep -q 'checksum mismatch' "$scratch/log"
curl() { printf complete > "$drafter.tmp"; }
run_with_spinner download "$scratch/log" download_dflash
valid_drafter "$drafter"

python3() { return 19; }
cmake() { touch "$scratch/cmake-ran"; }
if run_with_spinner build "$scratch/log" build_maya; then exit 1; else rc=$?; fi
[[ "$rc" == 19 && ! -e "$scratch/cmake-ran" ]]

model_path="$scratch/model"
mkdir -p "$model_path/pack/tokenizer"
for file in maya-exl3.gguf pack/dense.bin pack/index.txt pack/native_experts.txt pack/tokenizer/vocab.json; do
  echo data > "$model_path/$file"
done
echo 'file 0 shard.safetensors' > "$model_path/pack/exl3.txt"
if has_pack_files; then exit 1; fi
echo weights > "$model_path/shard.safetensors"
has_pack_files
