"""Reader for CIVIDEC ROSY *histogram-mode* HDF5 files.

libra-toolbox (v0.10) ``prt.load_data_from_file`` expects the older event-list
layout (``"Channel A/Amplitude-Timestamp"``, attribute ``"Active channels"``).
The FLiBe-1L-run-1 PRT files on Zenodo (record 17715864) were written in a
newer layout that stores only pre-binned data:

    /channel a/rate        (time [s], total counts[, coincidence counts])  1 s bins
    /channel a/spectrum    (amplitude [mV], energy [MeV], counts[, coincidence counts])
    /coincidence spectrum  (amplitude [mV], counts)   summed-amplitude, hardware coincidences

Caveat found while building this example: the per-channel ``"total counts"``
attribute wraps at 5e7, so always use the sum of the ``spectrum``/``rate``
arrays instead.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import h5py
import numpy as np

CHANNELS = ("a", "b", "c", "d")
ATTR_WRAP = 50_000_000


def load_histogram_file(filename: str | Path) -> dict:
    """Return ``{"meta": {...}, "a": {...}, ..., "coincidence_spectrum": {...}}``.

    Each channel dict has ``rate_t`` [s], ``rate`` [counts per 1 s bin],
    ``rate_coinc`` (or None), ``mV``, ``E_factory`` [MeV], ``spectrum``,
    ``spectrum_coinc`` (or None), and ``attrs``.
    """
    out: dict = {}
    with h5py.File(filename, "r") as f:
        meta = {k: (v.item() if hasattr(v, "item") and np.ndim(v) == 0 else v)
                for k, v in f.attrs.items()}
        meta["start"] = datetime.strptime(meta["start time"], "%a %b %d %H:%M:%S %Y")
        out["meta"] = meta
        for ch in CHANNELS:
            g = f[f"channel {ch}"]
            r = g["rate"][()]
            s = g["spectrum"][()]
            d = {
                "attrs": dict(g.attrs),
                "rate_t": r["time [s]"],
                "rate": r["total counts"].astype(np.int64),
                "rate_coinc": r["coincidence counts"] if "coincidence counts" in r.dtype.names else None,
                "mV": s["amplitude [mV]"],
                "E_factory": s["energy [MeV]"],
                "spectrum": s["counts"].astype(np.int64),
                "spectrum_coinc": s["coincidence counts"] if "coincidence counts" in s.dtype.names else None,
            }
            d["total"] = int(d["spectrum"].sum())
            attr_total = int(d["attrs"]["total counts"])
            d["attr_total_wrapped"] = attr_total != d["total"] and attr_total == d["total"] % ATTR_WRAP
            out[ch] = d
        if "coincidence spectrum" in f:
            cs = f["coincidence spectrum"][()]
            out["coincidence_spectrum"] = {"mV": cs["amplitude [mV]"], "counts": cs["counts"]}
    return out


def rebin(x: np.ndarray, y: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray]:
    """Merge every ``n`` bins (x averaged, y summed)."""
    m = len(x) // n * n
    return x[:m].reshape(-1, n).mean(1), y[:m].reshape(-1, n).sum(1)
