# Colab Lodge release notes

The project was renamed from Colab Launch Kit. `colab-lodge` is the current command; the `colab-launch` symlink and the old repository URL both still work.

## GPU fallback and fairer retries

December 8, 2026. G4 capacity was refused on every attempt across two nights, so a wait spent its whole window on one card. `--fallback A100,H100` now tries each named GPU inside the same round and takes the first that allocates: a full G4 costs a second instead of a five-minute nap. A100 requests ask for high RAM, because the large MoE presets keep experts in system memory, and the engine is compiled for the compute capability the VM reports instead of a hard-coded `sm_120`.

Retries are also less rude. The backoff carries 20% jitter so attempts from several machines do not land together, and a 429 widens the wait to three minutes for the rest of the window instead of ending it. Without `--wait-minutes` a 429 is still terminal, because there is no window to spend.

Neither the A100 nor the H100 path has been exercised by an actual allocation yet. A failed setup releases the assignment automatically.

## Live connection test

On December 7, 2026 the CPU allocation succeeded with Colab CLI 0.8.0, but the SSH handshake returned HTTP 403. The launcher released that assignment. Google's 0.8.1 update fixes this handshake, and the launcher now checks the CLI version before allocating. [Official SSH fix](https://github.com/googlecolab/google-colab-cli/pull/325)

To reproduce, install the pinned CLI in the README and run `./colab-lodge smoke`. It starts a loopback-only HTTP server on a fresh CPU runtime, checks its session-specific response from the client, closes the forward, verifies the local port closed, opens a new forward and checks the response again. A five-minute client timer covers the test. The normal success path stops the runtime immediately. Follow with `colab sessions` and `colab usage`. This tests the same allocation, SSH and shutdown paths used by the model presets. It downloads no weights and measures no inference speed.

```text
Starting Colab CPU session smoke-b922690b769d with a five-minute stop timer.
HTTP 200 from http://127.0.0.1:18100/health.json • matched remote session smoke-b922690b769d
Local port closed. Reopening SSH tunnel to the same server...
HTTP 200 from http://127.0.0.1:18100/health.json • matched remote session smoke-b922690b769d
[colab] Stopping session 'smoke-b922690b769d'...
[colab] Session terminated.
Local port closed. Colab confirmed the test assignment was released.
[colab] No active sessions found on server.
Usage rate: 0.00/hr
Active assignments: 0
```

[Shareable image from this run](connection-test.png)

## GLM Flash profile

Run `./colab-lodge up glm-flash-uncensored`. By default it makes one allocation attempt on a G4. The engine is Project Maya v1.1.74. The model is GLM-5.3-Flash, 321B total parameters with 18B active per token. MikeRoz's EXL3 2.51 bits-per-weight, head-6 quant is 98.123 GiB across the repository. The separate 665 MiB DFlash2 Q4_K_M file is the speculative decoding model. The preset uses 131,072 tokens of context, k8v4 cache and a 0.95 speculative threshold. The regular FP8 model, the 3.05/4.05 variants and @0xSero's Spark build are distinct downloads. [Quant card](https://huggingface.co/MikeRoz/GLM-5.3-Flash-Uncensored-2.51bpw-h6-exl3) · [Benchmark and configuration](https://github.com/alesha-pro/tools/tree/f097202af13ba588b4b2decc556a39de8e8e8dd0/colab-g4-glm53)

The upstream author measured 102.3 generated tokens/s on a Colab G4 with this configuration and reported 10–12 minutes for a cold start. At their observed rate of 10.05 CU/hour, 30 minutes including setup costs about 5.03 CU. Check the live rate after allocation. Record the actual hardware, time to first answer, generated tokens/s, a sample completion, starting and ending balances and confirmation that the assignment ended. Keep the host awake and connected through shutdown. The local timer cannot contact Google during sleep or a network outage.

## Connect T3 through CLIProxyAPI

For a T3 process running on the same machine as the Colab tunnel, the direct API is `http://127.0.0.1:18100/v1`. For a proxy process on another machine, loopback refers to that machine. Give the proxy its own loopback port leading back to the first machine.

| From | To |
| --- | --- |
| T3 client on the Mac, port 18317 | CLIProxyAPI on the proxy host, port 8317 |
| CLIProxyAPI upstream on the proxy host, port 28100 | Mac Colab tunnel, port 18100 |
| Mac Colab tunnel, port 18100 | Maya in the Colab VM, port 8090 |

For a session-scoped relay, run this on the machine hosting the Colab tunnel. Replace `proxy-host` with its SSH destination. Stop the SSH process when the session ends.

```sh
ssh -NT -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 \
  -R 127.0.0.1:28100:127.0.0.1:18100 proxy-host
```

Merge the following entry into the existing configuration of CLIProxyAPI **v8.0.69**, preserving other providers. `sk-local` is the upstream placeholder accepted on the private model endpoint. Clients authenticate to the proxy with their separate frontend credential.

```yaml
api-keys:
  openai-compatibility:
    - name: colab-lodge
      base-url: http://127.0.0.1:28100/v1
      keys:
        - api-key: sk-local
          proxy-url: direct
      models:
        - name: glm-5.3-flash-uncensored-2.51bpw
          alias: colab-glm-flash
```

Use the alias from T3's Claude driver through its proxy wrapper. Verify the alias is selectable, send a real streaming turn that reads a small file with a known value, check the tool argument and answer, then disconnect the G4 and confirm that the request fails without charging another provider. Keep Colab, provider subscription quota and proxy request metrics separate. [Versioned provider configuration](https://github.com/router-for-me/CLIProxyAPI/blob/v8.0.69/config.example.yaml#L972-L1011)

## Release phases

1. **Launcher and workload examples.** The kit includes the catalog, preflight, capacity wait, local stop timer and a real T4 simulation.
2. **GLM and T3 acceptance.** Complete one inference run with the tuned Flash preset and one real T3 tool turn on that endpoint. Compare MikeRoz's 3.05 and 4.05 EXL3 builds on the same coding and tool tasks. Record output quality, decode speed and actual CU per completed task. Include a regular GLM Flash build for comparison.
3. **Catalog validation.** Run one small L4 preset and one larger G4 preset that uses system RAM. Measure peak disk and memory including the cache, drafter and engine. Keep Spark experimental until it runs at the published context length on the target GPU.
4. **Studio.** Validate ComfyUI as a separate image/video workflow. Its acceptance check is a generated output file and measured units for the job.

## Review evidence · November 30, 2026

- The original `./colab-lodge up glm-flash-uncensored --dry-run` raised `ValueError: superalesha`. The original unit test explicitly skipped that preset. The kit now ships the remote provisioning portion of the upstream launcher with its license. Run `./colab-lodge up glm-flash-uncensored --dry-run` to inspect it locally.
- Colab CLI 0.8.0 returns exit code zero and a “not found” message for a missing named session. Its default named SSH proxy can create a CPU session when the name is missing. The kit checks the server assignment list and the allocated GPU before provisioning. SSH uses the existing-session command mode. The local controller records the account, assignment and stop deadline before opening the tunnel. Failed shutdown checks retain the recovery record.
- The earlier scratch launcher only killed the inference process in its timer. Its live path also omitted the advertised local forward. The canonical launcher calls `colab stop` and checks Google's assignment list. The GLM preset uses VM port 8090 and validates the expected model through the local tunnel.
- Reproduce the offline lifecycle checks with `python3 -m unittest discover -s tests -v`. The fake Colab CLI covers successful allocation, busy capacity, setup failure, failed shutdown, expired timers, account changes and a session name reused for a different assignment.
- An isolated instance of CLIProxyAPI 8.0.69 reached a synthetic Mac upstream through a reverse SSH tunnel. Model listing, chat completions, Anthropic Messages, tool arguments and streamed tool completion passed. Four upstream requests used the configured GLM model ID. The temporary proxy and tunnels were removed. Production T3 integration and GPU inference are still pending.

## Live smoke test · November 30, 2026

The signed-in account started with 200.00 CU and zero active assignments. For the first G4 attempt we ran the previously committed launcher with the 2.51 bpw preset, a dedicated session name and a 30-minute local stop timer. Colab returned “Service Unavailable” during allocation after about 35 seconds. The second attempt used the revised launcher and checked its pinned weight manifests before requesting the G4. Colab again returned “Service Unavailable.” Neither attempt reached model setup or inference.

Between attempts a separate CPU session succeeded. We used the following CLI operations with a fresh session name, ran Python on Google's runtime and received `56` over SSH. The stop command exited successfully. The final server-side checks showed no active sessions, zero assignments, 0.00 CU/hour and a 200.00 CU balance.

```sh
colab new -s "$session"
colab ssh -s "$session" -- python3 -c 'print(7*8)'
colab stop -s "$session"
colab sessions
colab usage
```

To repeat the G4 test, run `./colab-lodge up glm-flash-uncensored --minutes 30` from an awake, connected host. Once ready, obtain a completion from the local endpoint, then run `./colab-lodge down` and record Google's assignment count and balance. G4 throughput, cold-start time and GLM tool use on this account still need that test.

A second temporary CPU runtime exercised the launcher's actual SSH port-forward. We served a small JSON fixture over VM loopback port 8090, opened the kit tunnel, and read the exact fixture ID back from the Mac's local `/v1/models` route. We closed the tunnel and stopped the runtime. Google again reported no active sessions, 0.00 CU/hour and 200.00 CU. This verifies the real Colab transport independently of GLM.
