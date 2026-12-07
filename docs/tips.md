# Things to try with Colab compute units

## When G4 is busy, find what fills memory

Firworks switched to an A100 and reduced batch size after waiting for a G4 or H100. Another user reported a similar G4 shortage on December 1. Google says inventory and usage limits fluctuate. Before switching, identify where your own job fails. [Firworks’ reply](https://x.com/firworksyt/status/2129875751625228317) · [December 1 report](https://x.com/Fatesblind/status/2127616449279844451) · [Colab FAQ](https://research.google.com/colaboratory/faq.html)

**Try this.** For a training job that loads successfully and runs out of memory on the first step, halve the per-device microbatch. Double gradient accumulation to keep the same effective batch across optimizer updates. Measure elapsed time per update. For an embedding job, halve the number of documents encoded together and compare documents per minute. If loading the weights alone fails, change the model size, precision or supported offload configuration. The pinned GLM Flash and Qwen4 E3-NE6 recipes require G4. [Transformers memory guide](https://huggingface.co/docs/transformers/model_memory_anatomy) · [Gradient accumulation](https://huggingface.co/docs/accelerate/usage_guides/gradient_accumulation)

## Give a TPU a job you can measure

Bennett Buhner suggested trying TPUs in the Colab thread. The kit’s CUDA model launchers target NVIDIA hardware. A standalone JAX calculation gives you a small, independent TPU experiment. Inspect `colab run --help` for TPU variants offered by your CLI. A listed variant still needs a successful allocation. [TPU reply](https://x.com/BennettBuhner/status/2129872260626612293) · [Colab CLI](https://github.com/googlecolab/google-colab-cli) · [Google TPU performance guide](https://docs.cloud.google.com/tpu/docs/performance-guide)

**Try this.** In a TPU notebook, run the cell below. It compares two batch sizes on the same device. The warm-up compiles each shape. Waiting for each result makes the timer include execution. Compare matrices per second and stop the notebook when finished. These toy measurements describe this operation on the assigned device. [JAX benchmarking guide](https://docs.jax.dev/en/latest/benchmarking.html)

```python
import time
import jax
import jax.numpy as jnp

device = jax.devices("tpu")[0]
print(device)
multiply = jax.jit(lambda x: x @ x)
for batch in (1, 8):
    x = jax.device_put(jnp.ones((batch, 512, 512), dtype=jnp.bfloat16), device)
    multiply(x).block_until_ready()
    start = time.perf_counter()
    for _ in range(10):
        multiply(x).block_until_ready()
    print(batch, round(10 * batch / (time.perf_counter() - start), 1), "matrices/s")
```

## Turn one model session into a playable artifact

Sero shared a small sand-surfing game made with Qwen4. A later recipe post used a different hardware arrangement with the lookup table on a Mac mini. When comparing runs, record the model revision, hardware, context and where the lookup table lived. The kit’s Qwen4 preset uses its own pinned text-serving recipe. [Game example](https://x.com/0xSero/status/2129258365583020169) · [Hardware example](https://x.com/0xSero/status/2129601199758545191) · [Kit recipe](sero-qwen4.md)

**Try this.** Sketch a one-button game where the player keeps a paper plane airborne through three wind zones. Ask the model for a single HTML file, save it locally and play it twice. Check that restart resets the score and that the space bar works after the first crash. Time the complete playable result, including fixes. The saved game stays playable after `./colab-launch down`.

## Turn a desk tap into a playback control

One reply describes training a classifier to distinguish where someone taps on a desk and mapping the position to play or pause. To try it, record left and right taps in two separate recording sessions. Train on clips from the first session and score clips from the second. Compare against a simple loudness threshold before adding more desk positions. Download the classifier, then test playback locally after the Colab session ends. [Original desk-tap experiment](https://x.com/Heamanth_alturi/status/2129869199518634365)

## Compare one chat with a queue

Sero’s E3-NE6 model card reports both single-request speed and aggregate throughput across concurrent requests. To test a local text API, prepare four independent summaries with the same output-token ceiling. Run all four serially, then send the same four together. Record time to the first visible token, time to the last completed summary and total generated tokens. A faster queue can still mean a longer wait for the first reply. [Publisher’s benchmark and hardware](https://huggingface.co/0xSero/Qwen4-35B-A3B-EXL3-E3-NE6/blob/f7d06ce8c32d81d5bb330da16f5e53783a192147/README.md)

Community reports and primary sources checked December 7, 2026. The experiments above are suggestions. This research used zero Colab units.
