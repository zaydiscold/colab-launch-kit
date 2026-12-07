"""A reproducible 2D heat experiment for colab run. Pass --image to emit its PNG."""
import base64
import io
import sys
import time
from datetime import datetime, timezone

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import torch


def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    hardware = torch.cuda.get_device_name() if device.type == "cuda" else "CPU"
    axis = torch.linspace(-1, 1, 192, device=device)
    y, x = torch.meshgrid(axis, axis, indexing="ij")
    temperature = sum(amp * torch.exp(-((x - cx)**2 + (y - cy)**2) / width)
                      for cx, cy, amp, width in [(-.42,.22,1,.008), (.25,.35,.8,.016), (.08,-.35,.9,.01)])
    frames = [temperature.cpu().numpy().copy()]
    initial = temperature.sum().item()
    start = time.monotonic()
    for step in range(1, 513):
        neighbors = sum(temperature.roll(shift, dim) for shift, dim in ((1,0),(-1,0),(1,1),(-1,1)))
        temperature = temperature + .2 * (neighbors - 4 * temperature)
        if step in (128, 512):
            frames.append(temperature.cpu().numpy().copy())
    elapsed = time.monotonic() - start
    drift = abs(temperature.sum().item() - initial) / initial
    assert drift < .0001
    print(f"{hardware} | 192 x 192 | 512 steps | {elapsed:.3f}s | heat drift {drift:.2e}", flush=True)
    if "--image" in sys.argv:
        fig, axes = plt.subplots(1, 3, figsize=(12, 5), facecolor="#12151b")
        fig.subplots_adjust(left=.045, right=.955, top=.77, bottom=.15, wspace=.05)
        for ax, frame, label in zip(axes, frames, ["INITIAL FIELD", "128 STEPS", "512 STEPS"]):
            ax.imshow(frame, cmap="inferno", vmin=0, vmax=1)
            ax.axis("off")
            ax.set_title(label, color="#bfc8ce", fontsize=10, loc="left")
        fig.text(.045,.89,"Heat diffusion on Google Colab", color="white", size=24)
        fig.text(.045,.064,f"{hardware}   /   192 × 192 grid   /   {elapsed:.3f} s compute   /   {datetime.now(timezone.utc):%Y-%m-%d %H:%M UTC}",color="#c9d4db",size=12)
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=120)
        print("HEAT_PNG=" + base64.b64encode(buf.getvalue()).decode())


if __name__ == "__main__":
    main()
