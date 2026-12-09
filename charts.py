import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime

def make_chart(signal):
    Path("charts").mkdir(exist_ok=True)
    closes = signal.get("candles", [])
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(range(len(closes)), closes, linewidth=1.5, label="Close")
    ax.axhline(signal["entry"], linestyle="--", label=f'Entry {signal["entry"]:.2f}')
    ax.axhline(signal["sl"], linestyle="--", label=f'SL {signal["sl"]:.2f}')
    for i, target in enumerate(signal["targets"], 1):
        ax.axhline(target, linestyle=":", label=f'T{i} {target:.2f}')
    ax.axhline(signal["support"], alpha=0.5, linestyle="-.", label=f'Support {signal["support"]:.2f}')
    ax.axhline(signal["resistance"], alpha=0.5, linestyle="-.", label=f'Resistance {signal["resistance"]:.2f}')
    ax.set_title(f'GTI PRO | {signal["symbol"]} | {signal["signal"]}')
    ax.set_xlabel("Recent 5-minute candles")
    ax.set_ylabel("Price")
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=7, ncol=2)
    fig.tight_layout()
    path = f'charts/{signal["symbol"]}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return path
