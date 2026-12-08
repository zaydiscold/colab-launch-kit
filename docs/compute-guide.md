# What your Colab units can run

Checked December 7, 2026. The figures below use US plan listings and one published hardware measurement. Research cost was $0 and 0 Colab compute units (CU). The smoke command was checked against the installed CLI help. Running it on an actual GPU consumes units.

1. **Find your monthly allowance.** Google lists 50 CU for Google AI Plus, 200 for Pro, 1,000 for Ultra 5x and 2,000 for Ultra 20x. Check the Colab balance on the Google account that holds your eligible plan. Colab CU have their own balance, separate from credits for other Google products. [Google One plan comparison](https://one.google.com/about/google-ai-plans/) · [Google One Ultra benefits](https://support.google.com/googleone/answer/16286513?hl=en)

2. **Translate units into a time budget.** Divide available CU by the GPU’s CU/hour. An upstream run measured 10.05 CU/hour on G4 and reported about 18.05 on H100. At those rates, Pro buys about 19.9 G4 hours or 11.1 H100 hours. Ultra 5x buys 99.5 or 55.4 hours. Ultra 20x buys 199.0 or 110.8 hours. These estimates assume you spend the entire allowance on that GPU and can obtain it. Downloads and setup use rented time, too. The upstream flagship took 10–12 minutes to start, around 1.7–2.0 CU at that G4 rate. [Upstream measurements](https://github.com/alesha-pro/tools/tree/main/colab-g4-glm53#compute-units--cost)

3. **Treat availability as a separate question.** On December 7, @0xSero described roughly 200 hours on an RTX PRO 6000 or H100. That arithmetic fits the larger Ultra allowance on G4. Firworks replied that neither G4 nor H100 was available to them and they eventually used an A100 with smaller batches. One user’s experience gives no current inventory or probability for your account. Google describes accelerator availability and limits as variable. [Original post](https://x.com/0xSero/status/2129867928296431846) · [Firworks reply](https://x.com/firworksyt/status/2129875751625228317) · [Google Colab FAQ](https://research.google.com/colaboratory/faq.html)

   For an opt-in foreground wait, use `./colab-lodge up glm-flash-uncensored --wait-minutes 10 --minutes 30`. The launcher retries an allocation refusal or service-unavailable response only after confirming the account and assignment list are unchanged. The retry delay starts at 30 seconds, doubles to a five-minute maximum and carries 20% jitter. A timeout, hard quota error, ambiguous inventory, or account switch ends the wait. A rate limit (429) is treated as speed control: the wait widens to three minutes instead of ending, and it ends the wait only when no window was given. The wait limit governs the start of the next request; an in-flight request can finish later. The 30-minute stop timer applies to the rental. Ctrl-C or `./colab-lodge down` cancels the wait. A second launcher sharing the same state directory cannot start a competing queue. Omitting `--wait-minutes` makes one attempt. [Launcher](../colab-lodge)

4. **Choose a job with a saved result.** For fine-tuning, run a small LoRA experiment and save the adapter and held-out scores. For embeddings, encode a set of documents and save vectors with stable document IDs. For image generation, render a small fixed set of seeds and save the images and settings. For simulation, run a parameter sweep and save summary statistics per seed. For a private interactive model session, use a catalog preset and time one representative task. Training, embedding and simulation scripts can use the Colab CLI directly. [PEFT LoRA](https://huggingface.co/docs/peft/package_reference/lora) · [Sentence Transformers](https://sbert.net/docs/quickstart.html) · [Diffusers](https://huggingface.co/docs/diffusers/quicktour) · [JAX random sampling](https://docs.jax.dev/en/latest/random-numbers.html)

5. **Choose a fallback that fits the bottleneck.** If the model already loads but a training step runs out of memory, lower the microbatch size and accumulate gradients to preserve the effective batch size. For embedding or image inference, process fewer inputs together. For simulation, split independent trajectories across batches. If loading weights alone exhausts memory, smaller batches cannot solve that. Choose smaller or more aggressively quantized weights, use a supported offload path, or wait for a larger GPU. Confirm the preset’s accelerator and engine requirements before switching. [Transformers memory guide](https://huggingface.co/docs/transformers/model_memory_anatomy) · [Kit catalog audit](catalog-audit.md)

6. **Check the account and runtime rules before starting.** Run `colab usage` and `colab sessions` to capture the starting balance, current burn rate and existing sessions. Google restricts SSH and primarily web-UI interaction on free managed runtimes without a positive balance. Across managed runtimes it prohibits unrelated public web services and other specified uses. Keep an interactive model endpoint private. The social post’s gaming suggestion provides no entitlement to a general-purpose cloud desktop. [Google’s restricted activities](https://research.google.com/colaboratory/faq.html#disallowed-activities) · [Colab CLI](https://github.com/googlecolab/google-colab-cli)

7. **Test a small job before downloading weights.** From a shell with the authenticated Colab CLI, the following creates a temporary local script, requests a T4, checks its GPU with a small matrix multiplication and prints the result. The CLI releases the session when the script finishes. Use this only when ready to spend CU. [Colab CLI](https://github.com/googlecolab/google-colab-cli)

   ```sh
   (
     workdir=$(mktemp -d) || exit 1
     trap 'rm -f "$workdir/smoke.py"; rmdir "$workdir"' EXIT
     cat > "$workdir/smoke.py" <<'PY'
   import torch

   x = torch.ones((128, 128), device="cuda")
   value = (x @ x)[0, 0].item()
   assert value == 128.0
   print(torch.cuda.get_device_name(0), value)
   PY
     COLAB_CLI_ASSIGN_RETRIES=0 colab run --gpu T4 "$workdir/smoke.py"
   )
   colab sessions
   colab usage
   ```

8. **Run the actual task with a stop condition.** For an interactive model, preview the install with `./colab-lodge up glm-flash-uncensored --minutes 30 --dry-run`. Omit `--dry-run` only when ready to rent. That example budgets about 5.03 CU at the measured G4 rate. For batch jobs, use `colab run --gpu T4 job.py` (or the GPU your job requires), and write outputs to durable storage from the job before it exits. Colab’s VM disk is temporary. [Upstream rate](https://github.com/alesha-pro/tools/tree/main/colab-g4-glm53#compute-units--cost) · [Colab runtime lifecycle](https://research.google.com/colaboratory/faq.html)

9. **Confirm shutdown and compare actual cost.** For a launcher session, run `./colab-lodge down`. For a one-shot script, check `colab sessions` after it exits. If the new assignment remains, stop that specific session with `colab stop -s NAME`. Run `colab sessions` and `colab usage` again. Compare balance, elapsed time, startup time and completed items. Other running sessions can contribute to the account-wide balance change. [Colab CLI](https://github.com/googlecolab/google-colab-cli)
