# Qwen text presets

These presets request one GPU and start a text server with an 8,192-token context. The download and engine revision checks passed on December 7, 2026. GPU allocation, CUDA build, inference, peak memory and throughput still need a real Colab run.

| Command | Requested GPU | Weight download | Source |
|---|---|---:|---|
| `./colab-launch up qwen4-35b --minutes 60` | G4 | 37,308,182,816 bytes | [bartowski Q4_K_M](https://huggingface.co/bartowski/Qwen4-35B-A3B-GGUF/blob/beca70cfdea28322e3ed11e224848936fb0ccfc6/Qwen4-35B-A3B-Q4_K_M.gguf) |
| `./colab-launch up qwen4-35b-abliterated --minutes 60` | G4 | 36,007,915,296 bytes | [OpenUncensored Q4_K_M](https://huggingface.co/OpenUncensored/Qwen4-35B-A3B-Uncensored-GGUF/blob/81a0b3d826fcfb27cdc3a04ee91df94218a451d7/Qwen4-35B-A3B-Uncensored-Q4_K_M.gguf) |
| `./colab-launch up qwen38-27b-hauhaucs --minutes 60` | L4 | 15,705,860,224 bytes | [HauhauCS IQ4_XS](https://huggingface.co/HauhauCS/Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-MTP-GGUF/blob/993a5971fda8f30dd1b7eb2654792ba4415c7460/Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-IQ4_XS.gguf) |

All three files were publicly readable without a token. Preflight checks the exact published model revision and filename before allocation. On the VM the launcher downloads that file, starts the pinned llama.cpp server against its local path and advertises the preset name as the API model ID. The standard and abliterated Qwen4 files both include the PLE lookup table. The text presets omit the optional vision encoder and speculative decoder. [Qwen4 architecture support](https://github.com/ggml-org/llama.cpp/blob/dd3417bdc5072487e8d3b2e2e631de29eefd3c23/src/models/qwen4exp.cpp) · [OpenUncensored model card](https://huggingface.co/OpenUncensored/Qwen4-35B-A3B-Uncensored-GGUF/blob/81a0b3d826fcfb27cdc3a04ee91df94218a451d7/README.md)

## Verification

The Hugging Face revision API with `?blobs=true` supplied exact file sizes. Anonymous HEAD requests succeeded for all three weights. A GET with `Range: bytes=0-16777215` exposed `general.architecture=qwen4exp`, `qwen4exp.ple.layers` and `per_layer_token_embd.weight` in both Qwen4 files. The HauhauCS header identified `general.architecture=qwen35`. Both architecture identifiers appear in the pinned engine. File listing, range and source checks cost $0 and used zero Colab units. [Engine architecture registry](https://github.com/ggml-org/llama.cpp/blob/dd3417bdc5072487e8d3b2e2e631de29eefd3c23/src/llama-arch.cpp)
