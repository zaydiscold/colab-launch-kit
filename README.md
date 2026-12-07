# Colab Launch Kit

Run open-weight models on Google Colab from your terminal. Pick a preset, inspect its download, set a stop time and get a private model API on your computer. For short experiments, run a Python file on a fresh runtime and take the result home.

## Start here

Use macOS or Linux with Python 3.10+, OpenSSH, Git and [uv](https://docs.astral.sh/uv/getting-started/installation/). On Windows, run the commands inside WSL.

```sh
git clone https://github.com/zaydiscold/colab-launch-kit.git
cd colab-launch-kit
uv tool install google-colab-cli==0.8.0
colab usage                                   # sign in and read this account's CU balance
./colab-launch models                         # preset keys, hardware and estimated size
./colab-launch up qwen38-27b-hauhaucs --dry-run
./colab-launch check qwen38-27b-hauhaucs      # check the published files without renting
```

## Run a model

This example requests an L4 for the 15.71 GB HauhauCS quant. The 60-minute timer includes download, build and inference. Keep the controlling computer awake and online until shutdown is confirmed.

```sh
./colab-launch up qwen38-27b-hauhaucs --minutes 60
curl -fsS http://127.0.0.1:18100/v1/models
curl -fsS http://127.0.0.1:18100/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen38-27b-hauhaucs","messages":[{"role":"user","content":"What is 7 times 8?"}],"max_tokens":64}'
./colab-launch down
colab sessions
colab usage
```

For another preset, read its model ID from `/v1/models`. An agent can pass `--yes` when the operator has authorized the rental. Use `./colab-launch status` for the current balance and deadline, `log` for recent server output and `tunnel` to reconnect. When a client runs on another machine, its localhost belongs to that machine. [T3 and CLIProxyAPI setup](docs/releases.md#connect-t3-through-cliproxyapi)

## When the GPU is busy

Add `--wait-minutes 20` to give the launcher a bounded window to retry a refused allocation on the requested accelerator. Leave it out for a single attempt. A second launch exits while the first is waiting. Ctrl-C or `./colab-launch down` cancels it. The rental timer begins with the allocation attempt that succeeds. Authentication errors, hard quota limits and uncertain inventory stop the wait. If shutdown cannot be confirmed, the kit retains the session record so you can run `down` again.

## Try a small experiment first

```sh
colab run --gpu T4 --timeout 120 examples/heat.py
colab sessions
colab usage
```

Colab ran 512 heat-diffusion steps on a Tesla T4. The 192 × 192 field conserved total heat to the precision reported by the script. The 0.071-second figure below measures the simulation loop. Runtime startup and plotting take additional time. The one-shot CLI released the VM on exit.

![Heat spreading on a Tesla T4 at the start, after 128 steps and after 512 steps](docs/heat-demo.png)

## Pick your next run

- **Qwen text.** Standard Qwen4, an abliterated Qwen4 and HauhauCS Qwen3.8 have pinned single-file weights. The experimental 0xSero Qwen4 preset also includes its n-gram table. The file checks passed. Colab inference for these presets still needs a live measurement. [Qwen GGUF presets](docs/qwen-presets.md) · [0xSero builds](docs/sero-qwen4.md)
- **GLM Flash.** `glm-flash-uncensored` selects GLM-5.3-Flash EXL3 at 2.51 bits per weight, a 98.123 GiB snapshot plus a 665 MiB drafter. The upstream author measured a 10–12 minute cold start on G4. [Quant, credits and verification](docs/releases.md)
- **Batch jobs and TPUs.** Run `./colab-launch tips` for experiments you can try with a smaller GPU or a TPU. [Community tips](docs/tips.md) · [Workloads and compute-unit guide](docs/compute-guide.md) · [Model file audit](docs/catalog-audit.md)

Use `./colab-launch hours` for estimates and `colab usage` for the live account rate. Each model has its own license. The adapted Flash installer carries its upstream MIT notice. [Upstream launcher](https://github.com/alesha-pro/tools/tree/main/colab-g4-glm53) · [Project Maya](https://github.com/mw00/project-maya) · [Colab usage rules](https://research.google.com/colaboratory/faq.html#disallowed-activities)
