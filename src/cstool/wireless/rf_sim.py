"""Simulated RF signal processing (no radio hardware).

Author: Saher Scafi
License: MIT

Generates a synthetic composite sinusoid plus noise, plots time/frequency
views, and prints detected peak frequencies. This does not capture live RF.

The original tone list (50–150 MHz) sits far above Nyquist for fs=2.048e6 Hz.
Default behavior keeps those parameters and explains the empty peak list.
Pass --in-band to use tones below Nyquist so students can see detections.
"""

from __future__ import annotations

from cstool.common.output import fail, info, ok, warn

ORIGINAL_TONES_HZ = [50e6, 75e6, 100e6, 125e6, 150e6]
IN_BAND_TONES_HZ = [50e3, 120e3, 250e3]
DEFAULT_FS = 2.048e6


def run_rf_explain(fs: float = DEFAULT_FS) -> int:
    nyquist = fs / 2.0
    info("Sampling theorem (classroom)")
    print(
        "A discrete-time recording can only represent frequencies below Nyquist "
        f"(fs/2). Here fs={fs:.4g} Hz so Nyquist={nyquist:.4g} Hz."
    )
    print(
        "The original demo tones are 50, 75, 100, 125, 150 MHz — millions of Hz "
        "above that limit — so peak detection often finds nothing. That is the lesson, "
        "not a broken install."
    )
    print(
        "Those MHz values are typical of real RF, but this script is a numpy "
        "simulation with a tiny sample rate, not an SDR."
    )
    print("Try: python -m cstool rf simulate --no-show --in-band")
    print("That uses 50/120/250 kHz tones, which sit under Nyquist for this fs.")
    print("The legacy script also swapped matplotlib psd's (Pxx, freqs) return; this CLI unpacks them correctly.")
    return 0


def run_rf_sim(
    show: bool = True,
    fs: float = DEFAULT_FS,
    duration: float = 1.0,
    in_band: bool = False,
) -> int:
    try:
        import matplotlib

        if not show:
            matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np
        from scipy.signal import find_peaks, periodogram
    except ImportError as exc:
        fail(f"RF simulation requires numpy, matplotlib, and scipy ({exc})")
        return 1

    tone_hz = list(IN_BAND_TONES_HZ if in_band else ORIGINAL_TONES_HZ)
    nyquist = fs / 2.0
    info(
        f"simulating RF (no hardware): fs={fs:.4g} Hz, duration={duration}s, "
        f"{len(tone_hz)} tones + Gaussian noise"
    )
    print(f"Nyquist (fs/2) = {nyquist:.4g} Hz")
    above = [freq for freq in tone_hz if freq >= nyquist]
    if above:
        warn(
            f"{len(above)} tone(s) are at or above Nyquist and will alias / disappear: "
            + ", ".join(f"{f:.4g}" for f in above)
        )
        warn("Use --in-band for detectable peaks, or: rf explain")
    elif in_band:
        ok("tones are below Nyquist — you should see peaks near 50, 120, 250 kHz")

    t = np.linspace(0, duration, int(duration * fs), endpoint=False)
    signal = np.zeros_like(t)
    for freq in tone_hz:
        signal += np.sin(2 * np.pi * freq * t)
    signal += np.random.normal(0, 0.5, signal.shape)

    plt.figure(figsize=(12, 8))
    plt.subplot(2, 1, 1)
    plt.plot(t, signal)
    plt.xlabel("Time (s)")
    plt.ylabel("Amplitude")
    plt.title("Time Domain Signal (simulated)")

    plt.subplot(2, 1, 2)
    # Plot with matplotlib; detect peaks with scipy (plt.psd scale/order is easy to get wrong).
    plt.psd(signal, NFFT=2048, Fs=fs)
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Power Spectral Density (dB/Hz)")
    plt.title("Frequency Domain Signal (simulated)")

    freq_bins, pxx = periodogram(signal, fs=fs, nfft=4096)
    max_power = float(np.max(pxx[1:])) if len(pxx) > 1 else 0.0
    height = max_power * 0.15 if max_power else 1.0
    peak_idx, _ = find_peaks(pxx, height=height, distance=8)
    peak_freqs = freq_bins[peak_idx]
    for freq in peak_freqs[:8]:
        plt.axvline(freq, color="red", alpha=0.4, linewidth=0.8)
    plt.tight_layout()

    if show:
        plt.show()
    else:
        plt.close("all")

    ok(f"detected {len(peak_freqs)} peak(s)")
    print("Detected peak frequencies:")
    for freq in peak_freqs:
        print(f"{freq:.2e} Hz")
    return 0
