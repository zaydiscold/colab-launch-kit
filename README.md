# Colab Lodge

**Check into a Colab GPU from your terminal. Check out before you overstay.**

Your Google AI Pro or Ultra plan already includes compute units that most people only spend on chat. Colab is a hotel with 96 GB rooms and a front desk that says no all night. This is the concierge: it works the desk for you, takes the first room that opens, and puts you in it.

G4 (96 GB Blackwell) first, then a 80 GB A100, then H100. Nothing gets rented until a room is actually yours, and the room gets cleaned out on a timer.

- **Front desk** (`--wait-minutes 90`): camps the desk with backoff and jitter, then pings you the second a GPU lands.
- **Curfew** (`--minutes 60`): local timer cancels the room whether or not this terminal is still open. `extend 30` for late checkout.
- **No double bookings:** a second launch is refused instead of quietly stacking a second runtime.
- **Walk the room first:** `check <model>` verifies the weights and `--dry-run` prints the exact VM script. Both are free.

## House rules

Google is the landlord, and this is how you keep the good rooms:

- One runtime at a time, so the desk never gets hit from two windows at once.
- Waiting is free. There is no timer until a GPU is assigned to you.
- Every refusal widens the gap (30s up to 5m) with ±20% jitter so retries don't land in one pile.
- A 429 means slow down, so it sits out 3 minutes instead of knocking again.
- `down` waits for Google to confirm the assignment is released. It doesn't just fire the request and hope.

## Book a room

```sh
git clone https://github.com/zaydiscold/colab-lodge.git
cd colab-lodge
uv tool install --force google-colab-cli==0.8.1
colab usage                      # sign in and read your units
./colab-lodge smoke              # free: SSH, tunnel reconnect, clean release
./colab-lodge up glm-flash-uncensored --wait-minutes 90 --minutes 60 --notify --keep-awake
```

The room serves an OpenAI-compatible API on `http://127.0.0.1:18100/v1`. Point any client, T3, or CLIProxyAPI at it.

```sh
./colab-lodge chat "Write a 3-line haiku about GPUs."   # test line + tok/s
./colab-lodge status --gpu                              # balance, timer, live nvidia-smi
./colab-lodge log -f                                    # housekeeping
./colab-lodge extend 30                                 # late checkout
./colab-lodge down                                      # hand the keys back
```

## Front desk

| Command | |
| --- | --- |
| `up <model>` | Book a GPU: `--wait-minutes`, `--minutes`, `--fallback A100,H100`, `--notify`, `--keep-awake`, `--dry-run` |
| `status [--gpu]` | Balance, active assignment, queued wait, timer, optional GPU stats |
| `extend <min> [--set]` | Push or set the curfew on a live room |
| `down` | Release the room and confirm it, or cancel a wait |
| `chat [prompt]` | Send a prompt to the local API and print tok/s |
| `log [-f] [-n N]` | Read or stream remote build and server logs |
| `tunnel` | Reconnect a dropped SSH forward |
| `models [-v]` | Presets with weight size, GPU tier and fit checks |
| `check <model>` | Verify pinned weight shards before spending anything |
| `hours` | Hours your plan buys per GPU |
| `smoke [--port N]` | Full connection and teardown rehearsal on a CPU runtime |
| `tips` | Short GPU and TPU experiments |

`--help` on any of them. `--dry-run` on `up` prints the VM script and spends nothing.

## Room rates

Compute units per hour, straight from Google's rate card:

| GPU | VRAM | CU/h | AI Pro (200 CU) | Ultra 5x (1,000) | Ultra 20x (2,000) |
| --- | ---: | ---: | ---: | ---: | ---: |
| T4 | 16 GB | 1.2 | ~166h | ~833h | ~1,666h |
| L4 | 24 GB | 1.8 | ~111h | ~555h | ~1,111h |
| A100 | 80 GB | ~7.5 | ~26h | ~133h | ~266h |
| G4 | 96 GB | 10.05 | ~20h | ~100h | ~199h |
| H100 | 80 GB | 18.05 | ~11h | ~55h | ~111h |

`./colab-lodge hours` prints the whole card plus your live rate. Cold starts count: pulling weights and building the engine is part of your rental.

## Rooms

`./colab-lodge models` lists what this actually serves, with download sizes and fit checks. Bigger than a G4 is not a flex if it doesn't fit.

- `glm-flash-uncensored`: GLM-5.3-Flash Uncensored, 321B MoE, 18B active (G4, A100, H100)
- `qwen38-27b-hauhaucs` and friends: 27B on L4 or G4 for cheap work
- `comfy`: image generation
- 20+ presets total, plus `glm-flash-*` quant variants

Wrong-sized request is caught before anything is rented. `--gpu` overrides the tier.

## One-shot jobs

No long-lived room needed:

```sh
colab run --gpu T4 --timeout 120 examples/heat.py
```

`colab run` builds a fresh VM, runs the file, and tears it down on exit.

## Details

- **Queue:** `--wait-minutes` retries refused allocations and 503s. The rental timer starts when a GPU allocates, never while waiting. Hard stops: expired sign-in, out of units, or a session that appears from elsewhere. `Ctrl-C` or another terminal's `down` cancels a wait.
- **Fallback:** `--fallback A100,H100` tries each GPU inside the same round, so a full G4 costs one second, not a five-minute nap. A100 asks for high RAM because large MoE presets keep experts in system memory. The engine is compiled for whatever card actually shows up.
- **Wake:** `--keep-awake` runs macOS `caffeinate` while waiting and provisioning. Keep the controlling machine awake and online until the release is confirmed.
- **T3 / CLIProxyAPI:** [wiring guide](docs/releases.md#connect-t3-through-cliproxyapi)
- **Compute math and file audit:** [compute guide](docs/compute-guide.md) · [catalog audit](docs/catalog-audit.md) · [tips](docs/tips.md)
- **Qwen presets:** [recipes](docs/qwen-presets.md) · [EXL3 builds](docs/sero-qwen4.md)
- **Release log and verified runs:** [docs/releases.md](docs/releases.md) · [connection test](docs/connection-test.png) · [heat demo](docs/heat-demo.png)

Requires macOS or Linux (WSL on Windows) with Python 3.10+, OpenSSH, Git and [uv](https://docs.astral.sh/uv/getting-started/installation/).

Each model keeps its own license. The adapted GLM installer keeps its upstream MIT notice. [Upstream GLM launcher](https://github.com/alesha-pro/tools/tree/main/colab-g4-glm53) · [Project Maya](https://github.com/mw00/project-maya) · [Colab usage rules](https://research.google.com/colaboratory/faq.html#disallowed-activities)
