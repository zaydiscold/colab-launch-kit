# Sourced into the Colab VM startup script. The shared readiness loop consumes $!.
repo=$1
revision=$2
context=$3
port=$4
model_dir=/content/models/qwen4-e3-ne6
export TORCH_CUDA_ARCH_LIST=12.0 MAX_JOBS=6
python3 -c 'import torch; assert torch.cuda.get_device_capability() == (12, 0), "This preset needs an SM120 CUDA GPU"'
command -v nvcc >/dev/null || { echo "CUDA toolkit nvcc is required to build ExLlamaV3" >&2; exit 1; }
python3 -m pip install 'setuptools>=77' wheel ninja huggingface_hub fastapi uvicorn 'transformers==4.57.6' tiktoken blobfile
python3 -m pip install --no-build-isolation 'exllamav3 @ git+https://github.com/sybil-solutions/exllamav3.git@ecab0d737981d6c10adabde9a2f881a58d4ce81e'
python3 - "$repo" "$revision" "$model_dir" <<'PY'
import sys
from huggingface_hub import snapshot_download
repo, revision, destination = sys.argv[1:]
snapshot_download(repo_id=repo, revision=revision, local_dir=destination, max_workers=8)
PY
export EXL3_EMBED_DEVICE=1 EXL3_PIECEWISE=1 EXL3_PIECEWISE_MAX_B=4 EXL3_MOE_SH_STREAM=1 EXL3_MOE_COOP_WIDE_B=1
export EXL3_MOE_SHGATE_PRE=1 EXL3_MTP_MERGE=1 EXL3_MTP_GRAPH=1 EXL3_GDN_REWIND_DEFER=1 EXL3_NGRAM_DEVICE=1
export EXL3_VERIFY_ASYNC=1 EXL3_GR_FUSED_MAX_R=64 EXL3_ROUTER_PF=8
nohup python3 -u "$model_dir/runtime/serve.py" -m "$model_dir" -ngr -mtp -ndt 2 -cs "$context" \
  --host 127.0.0.1 --port "$port" --served-model-name qwen4-35b-a3b > /content/colab-launch.log 2>&1 < /dev/null &
