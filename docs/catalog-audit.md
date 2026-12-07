# Catalog artifact audit

Checked November 30, 2026. The 18 presets include 17 weight selections and one empty ComfyUI installation. File counts and decimal GB below come from Hugging Face metadata at the linked revisions. Sizes include the listed weight, vision, table and drafter artifacts. Temporary packs, dependencies, cache, KV memory and CUDA allocations require separate measurements. No model weights were downloaded and no runtime was allocated.

## Preset selections

| Preset | Selection | Listed GB | Artifact access |
|---|---|---:|---|
| `deepseek-v41` | `--model DeepSeek-V4.1-Flash-1017 --ds4-quant exl3-2.25` | 362.652 | Public · exceeds G4 disk |
| `deepseek-v41-abliterated` | `--model DeepSeek-V4.1-Flash-1017 --ds4-quant abliterated-128g` | 284.199 | Gated · exceeds G4 disk |
| `glm53` | `--model glm-5.3-maya-xs` | 169.990 | Public |
| `inkling2-small` | `--model inkling-2-small-iq2_xxs-mix` | 154.094 | Public |
| `minimax-m31` | `--model minimax-maya-s` | 126.515 | Public |
| `minimax-m31-xs` | `--model minimax-maya-xs` | 97.050 | Public |
| `glm-flash-uncensored` | `pinned snapshot + DFlash2 Q4_K_M` | 106.055 | Public |
| `glm-flash-m` | `--model glm-maya-m` | 117.141 | Public |
| `glm-flash-derisked` | `--model glm-maya-m-derisked` | 117.141 | Public |
| `glm-flash-l` | `--model glm-maya-l` | 157.457 | Public |
| `glm-flash-spark` | `whole Spark snapshot via --model-dir` | 96.105 | Public |
| `hy4-flash` | `--model hy4-flash-maya-l` | 161.144 | Public |
| `cyber-frost` | `--model cyber-frost` | 113.439 | Public |
| `ling-air` | `--model ling-3.2-air-maya-l` | 60.053 | Public |
| `inkling2-mini` | `--model inkling-2-mini-maya-l` | 18.674 | Public |
| `qwen38-27b` | `Qwen3.8-27B-UD-Q4_K_XL.gguf` | 17.659 | Public |
| `qwen38-27b-uncensored` | `Qwen3.8-27B-Uncensored-Q4_K_M.gguf` | 16.811 | Gated |
| `comfy` | `user supplies a workflow and weights` | 0.000 | No weight selected |

## File evidence

Each link opens the artifact listing for the exact repository commit. “main” means the installer follows a moving reference and the link records the revision observed here. The HEAD column reports the anonymous response for one representative artifact in each row. Public metadata can list gated files.

| Preset | Repository at revision | Selected files | GB | Anonymous HEAD |
|---|---|---|---:|---|
| `deepseek-v41` | [turboderp/DeepSeek-V4.1-Flash-1017-exl3 @ 9183eaaeb](https://huggingface.co/turboderp/DeepSeek-V4.1-Flash-1017-exl3/tree/9183eaaeb6f08dff6ee5b6e34b852911cf6733c9) | 35 · `model-00001-of-00026.safetensors` | 158.608 | 200 |
| `deepseek-v41` | [peasantsmith/DeepSeek-V4.1-Flash-1017-Maya-GGUF @ 758b04c62](https://huggingface.co/peasantsmith/DeepSeek-V4.1-Flash-1017-Maya-GGUF/tree/758b04c62d2572f4381d067b32d4686a1c4275b3) | 2 · `Engram-BF16/model-00047-of-00048.safetensors, Engram-BF16/model-00048-of-00048.safetensors` | 203.073 | 200 |
| `deepseek-v41-abliterated` | [orcarouter/DeepSeek-V4.1-Flash-1017-abliterated-GGUF @ 349470a09](https://huggingface.co/orcarouter/DeepSeek-V4.1-Flash-1017-abliterated-GGUF/tree/349470a09c1fca35862b0796e726b9fe00a947df) | 4 · `Mix-128G/DeepSeek-V4.1-Flash-1017-abliterated-Mix-128G-00001-of-00005.gguf, Mix-128G/DeepSeek-V4.1-Flash-1017-abliterated-Mix-128G-00003-of-00005.gguf, Mix-128G/DeepSeek-V4.1-Flash-1017-abliterated-Mix-128G-00004-of-00005.gguf, Mix-128G/DeepSeek-V4.1-Flash-1017-abliterated-Mix-128G-00005-of-00005.gguf` | 113.976 | 401 |
| `deepseek-v41-abliterated` | [peasantsmith/DeepSeek-V4.1-Flash-1017-Maya-GGUF @ c33d87b8c](https://huggingface.co/peasantsmith/DeepSeek-V4.1-Flash-1017-Maya-GGUF/tree/c33d87b8c7a3b7d55e71324dc82395587a870b0b) | 2 · `Maya-XS/DeepSeek-V4.1-Flash-1017-Maya-XS-IQ1_S-00004-of-00005.gguf, Maya-XS/DeepSeek-V4.1-Flash-1017-Maya-XS-IQ1_S-00005-of-00005.gguf` | 161.285 | 200 |
| `deepseek-v41` | [deepseek-ai/DeepSeek-V4.1-Flash-1017 @ 1bae0e108](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017/tree/1bae0e1088993b9b82de08f59de5be5a34e42170) | 2 · `model-00001-of-00048.safetensors, config.json` | 0.971 | 200 |
| `deepseek-v41-abliterated` | [deepseek-ai/DeepSeek-V4.1-Flash-1017 @ 1bae0e108](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017/tree/1bae0e1088993b9b82de08f59de5be5a34e42170) | 2 · `model-00001-of-00048.safetensors, config.json` | 0.971 | 200 |
| `deepseek-v41-abliterated` | [peasantsmith/DeepSeek-V4.1-Flash-1017-Maya-GGUF @ c33d87b8c](https://huggingface.co/peasantsmith/DeepSeek-V4.1-Flash-1017-Maya-GGUF/tree/c33d87b8c7a3b7d55e71324dc82395587a870b0b) | 2 · `dspark/dspark.bin, dspark/dspark.json` | 7.968 | 200 |
| `glm53` | [peasantsmith/GLM-5.3-Maya-GGUF @ 2fb34fe0d](https://huggingface.co/peasantsmith/GLM-5.3-Maya-GGUF/tree/2fb34fe0d9398f33782b6ece7dca1bb798f8b168) | 4 · `Maya-XS/GLM-5.3-Maya-XS-00001-of-00004.gguf, Maya-XS/GLM-5.3-Maya-XS-00002-of-00004.gguf, Maya-XS/GLM-5.3-Maya-XS-00003-of-00004.gguf, Maya-XS/GLM-5.3-Maya-XS-00004-of-00004.gguf` | 169.990 | 200 |
| `glm-flash-m` | [peasantsmith/GLM-5.3-Flash-Maya-GGUF @ 6f6c6a839](https://huggingface.co/peasantsmith/GLM-5.3-Flash-Maya-GGUF/tree/6f6c6a8394c32f556c09bea0a06dce0b76a3dc37) (main) | 3 · `Maya-M/GLM-5.3-Flash-Maya-M-IQ2_S-00001-of-00003.gguf, Maya-M/GLM-5.3-Flash-Maya-M-IQ2_S-00002-of-00003.gguf, Maya-M/GLM-5.3-Flash-Maya-M-IQ2_S-00003-of-00003.gguf` | 116.004 | 200 |
| `glm-flash-m` | [peasantsmith/GLM-5.3-Flash-Maya-GGUF @ 6f6c6a839](https://huggingface.co/peasantsmith/GLM-5.3-Flash-Maya-GGUF/tree/6f6c6a8394c32f556c09bea0a06dce0b76a3dc37) (main) | 2 · `vision/mmproj-GLM-5.3-Flash-F16.gguf, vision/GLM-5.3-Flash-vocab.gguf` | 1.137 | 200 |
| `glm-flash-l` | [peasantsmith/GLM-5.3-Flash-Maya-GGUF @ 6f6c6a839](https://huggingface.co/peasantsmith/GLM-5.3-Flash-Maya-GGUF/tree/6f6c6a8394c32f556c09bea0a06dce0b76a3dc37) (main) | 4 · `Maya-L/GLM-5.3-Flash-Maya-L-IQ3_S-00001-of-00004.gguf, Maya-L/GLM-5.3-Flash-Maya-L-IQ3_S-00002-of-00004.gguf, Maya-L/GLM-5.3-Flash-Maya-L-IQ3_S-00003-of-00004.gguf, Maya-L/GLM-5.3-Flash-Maya-L-IQ3_S-00004-of-00004.gguf` | 156.319 | 200 |
| `glm-flash-l` | [peasantsmith/GLM-5.3-Flash-Maya-GGUF @ 6f6c6a839](https://huggingface.co/peasantsmith/GLM-5.3-Flash-Maya-GGUF/tree/6f6c6a8394c32f556c09bea0a06dce0b76a3dc37) (main) | 2 · `vision/mmproj-GLM-5.3-Flash-F16.gguf, vision/GLM-5.3-Flash-vocab.gguf` | 1.137 | 200 |
| `glm-flash-derisked` | [peasantsmith/GLM-5.3-Flash-Maya-M-Derisked-IQ2_S-GGUF @ b0a547456](https://huggingface.co/peasantsmith/GLM-5.3-Flash-Maya-M-Derisked-IQ2_S-GGUF/tree/b0a5474568ab4322ba4b74be5f34308fb4592d57) (main) | 3 · `GLM-5.3-Flash-Maya-M-Derisked-IQ2_S-00001-of-00003.gguf, GLM-5.3-Flash-Maya-M-Derisked-IQ2_S-00002-of-00003.gguf, GLM-5.3-Flash-Maya-M-Derisked-IQ2_S-00003-of-00003.gguf` | 116.004 | 200 |
| `glm-flash-derisked` | [peasantsmith/GLM-5.3-Flash-Maya-GGUF @ 6f6c6a839](https://huggingface.co/peasantsmith/GLM-5.3-Flash-Maya-GGUF/tree/6f6c6a8394c32f556c09bea0a06dce0b76a3dc37) (main) | 2 · `vision/mmproj-GLM-5.3-Flash-F16.gguf, vision/GLM-5.3-Flash-vocab.gguf` | 1.137 | 200 |
| `minimax-m31` | [peasantsmith/MiniMax-M3.1-Flash-Maya-GGUF @ 9d256f59f](https://huggingface.co/peasantsmith/MiniMax-M3.1-Flash-Maya-GGUF/tree/9d256f59f1abe27216511c82e3a8bbe4bd0930d0) | 4 · `Maya-S/MiniMax-M3.1-Flash-Maya-S-IQ2_XXS-00001-of-00003.gguf, Maya-S/MiniMax-M3.1-Flash-Maya-S-IQ2_XXS-00002-of-00003.gguf, Maya-S/MiniMax-M3.1-Flash-Maya-S-IQ2_XXS-00003-of-00003.gguf, Maya-S/MiniMax-M3.1-Flash-Maya-S-maya-indexers.bin` | 122.462 | 200 |
| `minimax-m31` | [Mia-AiLab/MiniMax-M3.1-Flash-EXL3-EAQ-v1-3.5-bpw @ fe796c405](https://huggingface.co/Mia-AiLab/MiniMax-M3.1-Flash-EXL3-EAQ-v1-3.5-bpw/tree/fe796c40546d8b28340c5ed85b892e181ee21dec) | 3 · `config.json, preprocessor_config.json, model-vision-00001-of-00001.safetensors` | 1.734 | 200 |
| `minimax-m31` | [Mia-AiLab/MiniMax-M3.1-Flash-EXL3-EAQ-v1-3.5-bpw @ fe796c405](https://huggingface.co/Mia-AiLab/MiniMax-M3.1-Flash-EXL3-EAQ-v1-3.5-bpw/tree/fe796c40546d8b28340c5ed85b892e181ee21dec) | 10 · `dspark/model-dspark-00001.safetensors` | 2.319 | 200 |
| `minimax-m31-xs` | [peasantsmith/MiniMax-M3.1-Flash-Maya-GGUF @ 9d256f59f](https://huggingface.co/peasantsmith/MiniMax-M3.1-Flash-Maya-GGUF/tree/9d256f59f1abe27216511c82e3a8bbe4bd0930d0) | 3 · `Maya-XS/MiniMax-M3.1-Flash-Maya-XS-IQ1_S-00001-of-00002.gguf, Maya-XS/MiniMax-M3.1-Flash-Maya-XS-IQ1_S-00002-of-00002.gguf, Maya-XS/MiniMax-M3.1-Flash-Maya-XS-maya-indexers.bin` | 92.997 | 200 |
| `minimax-m31-xs` | [Mia-AiLab/MiniMax-M3.1-Flash-EXL3-EAQ-v1-3.5-bpw @ fe796c405](https://huggingface.co/Mia-AiLab/MiniMax-M3.1-Flash-EXL3-EAQ-v1-3.5-bpw/tree/fe796c40546d8b28340c5ed85b892e181ee21dec) | 3 · `config.json, preprocessor_config.json, model-vision-00001-of-00001.safetensors` | 1.734 | 200 |
| `minimax-m31-xs` | [Mia-AiLab/MiniMax-M3.1-Flash-EXL3-EAQ-v1-3.5-bpw @ fe796c405](https://huggingface.co/Mia-AiLab/MiniMax-M3.1-Flash-EXL3-EAQ-v1-3.5-bpw/tree/fe796c40546d8b28340c5ed85b892e181ee21dec) | 10 · `dspark/model-dspark-00001.safetensors` | 2.319 | 200 |
| `inkling2-mini` | [peasantsmith/Inkling-2-Mini-Maya-GGUF @ f5bef914e](https://huggingface.co/peasantsmith/Inkling-2-Mini-Maya-GGUF/tree/f5bef914e8098c2f9920f59050c80ea3f17a54a4) | 1 · `Maya-L/Inkling-2-Mini-Maya-L-NVFP4.gguf` | 17.630 | 200 |
| `inkling2-mini` | [peasantsmith/Inkling-2-Mini-Maya-GGUF @ 7ab64bac7](https://huggingface.co/peasantsmith/Inkling-2-Mini-Maya-GGUF/tree/7ab64bac7090c9f77df551ac0fac98119494a2a5) | 1 · `vision/mmproj-Inkling-2-Mini-BF16.gguf` | 0.642 | 200 |
| `inkling2-mini` | [peasantsmith/Inkling-2-Mini-Maya-GGUF @ 370277193](https://huggingface.co/peasantsmith/Inkling-2-Mini-Maya-GGUF/tree/37027719327de5f574684b525ad88fe50c4ff222) | 1 · `drafter/dspark-Inkling-2-Mini-Q8_0.gguf` | 0.402 | 200 |
| `inkling2-small` | [peasantsmith/Inkling-2-Small-GGUF @ 929dc580e](https://huggingface.co/peasantsmith/Inkling-2-Small-GGUF/tree/929dc580eef5d7bbf32c53bcbce1c2280813f3c7) | 4 · `Inkling-2-Small-IQ2_XXS-mix-00001-of-00004.gguf, Inkling-2-Small-IQ2_XXS-mix-00002-of-00004.gguf, Inkling-2-Small-IQ2_XXS-mix-00003-of-00004.gguf, Inkling-2-Small-IQ2_XXS-mix-00004-of-00004.gguf` | 150.012 | 200 |
| `inkling2-small` | [peasantsmith/Inkling-2-Small-GGUF @ 929dc580e](https://huggingface.co/peasantsmith/Inkling-2-Small-GGUF/tree/929dc580eef5d7bbf32c53bcbce1c2280813f3c7) | 1 · `mmproj-Inkling-2-Small-F16.gguf` | 0.658 | 200 |
| `inkling2-small` | [peasantsmith/Inkling-2-Small-GGUF @ 929dc580e](https://huggingface.co/peasantsmith/Inkling-2-Small-GGUF/tree/929dc580eef5d7bbf32c53bcbce1c2280813f3c7) | 1 · `Inkling-2-Small-MTP-BF16.gguf` | 3.423 | 200 |
| `cyber-frost` | [peasantsmith/CYBER-FROST-3.8-PS-GUFF @ 32867bb9e](https://huggingface.co/peasantsmith/CYBER-FROST-3.8-PS-GUFF/tree/32867bb9e228afac427c136dd657b34b7c3f0e86) | 1 · `CYBER-FROST-3.8-PS-GUFF-Q5_K_M.gguf` | 112.535 | 200 |
| `cyber-frost` | [unsloth/Qwen3.8-Flash-Next-GGUF @ 766911a6b](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/766911a6b7369840a91dbcd95f9f997acaab6cd6) | 1 · `mmproj-F16.gguf` | 0.904 | 200 |
| `ling-air` | [peasantsmith/Ling-3.2-air-Maya-GGUF @ eb1c04217](https://huggingface.co/peasantsmith/Ling-3.2-air-Maya-GGUF/tree/eb1c04217e13453bf509f2c62d6688eb1757d844) | 2 · `Ling-3.2-air-Maya-L-IQ3_S-00001-of-00002.gguf, Ling-3.2-air-Maya-L-IQ3_S-00002-of-00002.gguf` | 59.184 | 200 |
| `ling-air` | [peasantsmith/Ling-3.2-air-Maya-GGUF @ eb1c04217](https://huggingface.co/peasantsmith/Ling-3.2-air-Maya-GGUF/tree/eb1c04217e13453bf509f2c62d6688eb1757d844) | 1 · `vision/Ling-3.2-air-mmproj-BF16.gguf` | 0.869 | 200 |
| `hy4-flash` | [peasantsmith/Hy4-Flash-Maya-GGUF @ 9d73294d2](https://huggingface.co/peasantsmith/Hy4-Flash-Maya-GGUF/tree/9d73294d20e1119d03d00ea81d1d352bfbe61ff4) | 1 · `Maya-L/Hy4-Flash-Maya-L-IQ4_XS-00001-of-00002.gguf` | 89.512 | 200 |
| `hy4-flash` | [peasantsmith/Hy4-Flash-Maya-GGUF @ 9d73294d2](https://huggingface.co/peasantsmith/Hy4-Flash-Maya-GGUF/tree/9d73294d20e1119d03d00ea81d1d352bfbe61ff4) | 1 · `Maya-XS/mmproj-Hy4-Flash-Maya-XS.gguf` | 0.785 | 200 |
| `hy4-flash` | [peasantsmith/Hy4-Flash-Maya-GGUF @ 9d73294d2](https://huggingface.co/peasantsmith/Hy4-Flash-Maya-GGUF/tree/9d73294d20e1119d03d00ea81d1d352bfbe61ff4) | 1 · `Maya-XS/Hy4-Flash-Maya-XS-IQ2_XXS-00002-of-00002.gguf` | 63.361 | 200 |
| `hy4-flash` | [peasantsmith/Hy4-Flash-Maya-GGUF @ 8027c703f](https://huggingface.co/peasantsmith/Hy4-Flash-Maya-GGUF/tree/8027c703f9b49924e610d900edf8bdba2d82d12a) | 1 · `mtp/Hy4-Flash-mtp-BF16.gguf_file` | 7.486 | 200 |
| `glm-flash-spark` | [0xSero/GLM-5.3-Flash-EXL3-Spark @ 2726c32b5](https://huggingface.co/0xSero/GLM-5.3-Flash-EXL3-Spark/tree/2726c32b5364943da6370fe48baca745e58e448d) (main) | 27 · `model-00001-of-00012.safetensors` | 96.105 | 200 |
| `glm-flash-uncensored` | [MikeRoz/GLM-5.3-Flash-Uncensored-2.51bpw-h6-exl3 @ d6eb7f518](https://huggingface.co/MikeRoz/GLM-5.3-Flash-Uncensored-2.51bpw-h6-exl3/tree/d6eb7f518c1a183f09bc677c1864b5a888625e27) | 24 · `model-00001-of-00013.safetensors` | 105.358 | 200 |
| `glm-flash-uncensored` | [Anbeeld/GLM-5.3-Flash-DFlash2-GGUF @ f3569acb7](https://huggingface.co/Anbeeld/GLM-5.3-Flash-DFlash2-GGUF/tree/f3569acb7f9cee95e66d24442d75536eb00ab842) | 1 · `GLM-5.3-Flash-DFlash2-Q4_K_M.gguf` | 0.697 | 200 |
| `qwen38-27b` | [unsloth/Qwen3.8-27B-GGUF @ 4af51b354](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/tree/4af51b3542f775b0a8e4b310bfb3f17e01c306c9) (main) | 1 · `Qwen3.8-27B-UD-Q4_K_XL.gguf` | 17.659 | 200 |
| `qwen38-27b-uncensored` | [orcarouter/Qwen3.8-27B-Uncensored-GGUF @ b2e5cef03](https://huggingface.co/orcarouter/Qwen3.8-27B-Uncensored-GGUF/tree/b2e5cef033c0832fff1cc8c4937865abab9455f4) (main) | 1 · `Qwen3.8-27B-Uncensored-Q4_K_M.gguf` | 16.811 | 401 |

## Reproduce the check

1. Check out the audited Maya commit. Its model definitions and JSON manifests specify which files to include. DeepSeek dispatches through `ds4_model` and `ds4_gguf_model`. For Mix-128G it skips shard 2 and fetches two Q6_K Engram shards from the Maya-XS directory. [Maya setup source](https://github.com/mw00/project-maya/blob/840462141b2573361d9841189cff68ad4c97eebb/maya.py) · [Maya manifests](https://github.com/mw00/project-maya/tree/840462141b2573361d9841189cff68ad4c97eebb/tools)
2. Fetch `https://huggingface.co/api/models/<repository>/revision/<commit>?blobs=true`. Match each selected path against `siblings[].rfilename`, sum `siblings[].size` in bytes and divide by 1,000,000,000. Sum the entire listing only for whole-snapshot selections.
3. Send an anonymous HEAD to `https://huggingface.co/<repository>/resolve/<commit>/<file>`, following redirects. A 401 for a listed weight plus the API’s gating flag identifies an access requirement. A missing path in an accessible revision is a different error.
4. For ComfyUI the setup installs software and custom nodes. Model downloads and their sizes depend on the workflow the user adds.

The two DeepSeek selections exceed the nominal 236 GB G4 disk before packing. Their bases plus required Engram tables alone total 361.681 GB and 275.261 GB respectively. The first-release Flash snapshot is 105.358 GB (98.123 GiB), plus 0.697 GB (665 MiB) for the drafter. Spark selects 96.105 GB, including twelve weight shards. Its publisher reports a DGX Spark run. G4 fit and throughput remain unmeasured. [Spark model card](https://huggingface.co/0xSero/GLM-5.3-Flash-EXL3-Spark)
