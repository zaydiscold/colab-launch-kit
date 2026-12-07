# @0xSero’s Qwen4-35B-A3B builds

## E3-NE6 for a local text API

Preview the launch with `./colab-launch up qwen4-e3-ne6 --dry-run`. To request a G4 and start the model with a local stop timer, use `./colab-launch up qwen4-e3-ne6 --minutes 60`. The timer includes the CUDA build, model download and loading time. Once ready, use `http://127.0.0.1:18100/v1` and model ID `qwen4-35b-a3b`. Use `./colab-launch down` to stop early.

The preset uses the publisher’s server and MTP decoding recipe. It defaults to a 32,768-token cache. The publisher measured retrieval out to 250,122 tokens with a 262,144-token cache and reports 265.4 tokens/s for one stream on a desktop RTX PRO 6000 Blackwell Max-Q. Colab G4 startup, memory use, speed, long context and tool calling still need a live run. The upstream text server exposes chat completions, streamed replies and tool calls. Vision requires separate validation. [Pinned E3-NE6 model card](https://huggingface.co/0xSero/Qwen4-35B-A3B-EXL3-E3-NE6/blob/f7d06ce8c32d81d5bb330da16f5e53783a192147/README.md) · [Server source](https://huggingface.co/0xSero/Qwen4-35B-A3B-EXL3-E3-NE6/blob/f7d06ce8c32d81d5bb330da16f5e53783a192147/runtime/serve.py) · [Pinned runtime](https://github.com/sybil-solutions/exllamav3/tree/ecab0d737981d6c10adabde9a2f881a58d4ce81e)

## MCG3 for an in-process comparison

MCG3 keeps non-expert projections at 16 bits. E3-NE6 quantizes selected projections to 6 bits so the runtime can use its faster decode path. Both builds retain the required BF16 n-gram table and its auxiliary file. The complete pinned snapshots total 60.243 GB for MCG3 and 57.788 GB for E3-NE6. The publisher records a failed 500,224-token prefill on MCG3. Plan a short-context text check first. [Pinned MCG3 model card and Python example](https://huggingface.co/0xSero/Qwen4-35B-A3B-EXL3-MCG3/blob/893b386483abe42e0e8533c3b0456567daf99c0a/README.md)

On an existing Linux CUDA machine with compatible PyTorch, nvcc and the Hugging Face CLI, run the following in a fresh working directory. These commands download the full MCG3 snapshot and build its matching runtime. Then run the Python example under “Running it” in the linked card from that working directory.

```bash
hf download 0xSero/Qwen4-35B-A3B-EXL3-MCG3 \
  --revision 893b386483abe42e0e8533c3b0456567daf99c0a --local-dir Qwen4-35B-A3B-EXL3-MCG3
git clone https://github.com/turboderp-org/exllamav3
git -C exllamav3 checkout --detach b92508bcaaecab0a680acc1161488446446c1d7a
git -C exllamav3 apply ../Qwen4-35B-A3B-EXL3-MCG3/runtime/exllamav3-qwen4-moe.patch
python3 -m pip install 'setuptools>=77' wheel ninja
python3 -m pip install --no-build-isolation ./exllamav3
```

## Verification on December 7, 2026

The E3-NE6 launch preview rendered valid Bash. The kit queried Hugging Face for the pinned revision, checked the required filenames and successfully sent a HEAD request for the first weight shard. For MCG3, `git apply --check` accepted the publisher’s patch against the upstream commit shown above. Download totals come from summing the published sibling sizes in decimal GB. These checks used public source and manifests, cost $0 and allocated no GPU. [E3-NE6 file manifest](https://huggingface.co/api/models/0xSero/Qwen4-35B-A3B-EXL3-E3-NE6/revision/f7d06ce8c32d81d5bb330da16f5e53783a192147?blobs=true) · [MCG3 file manifest](https://huggingface.co/api/models/0xSero/Qwen4-35B-A3B-EXL3-MCG3/revision/893b386483abe42e0e8533c3b0456567daf99c0a?blobs=true)
