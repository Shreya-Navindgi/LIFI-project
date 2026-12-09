"""Simulated hardware path B2 -> B3 -> B4 -> B5, so the link runs with no Raspberry Pi.

REWRITE + MODEL: the numbers below are ASSUMED, chosen so the link works at 1-2 m and fails
beyond about 2.5 m, as the paper reports qualitatively (paper V; FN1, FN2). They are not
measurements. Change them to match a real build.
"""
import math
import random

SAMPLES_PER_HALF_BIT = 8      # resolution of the simulated waveform; RX samples the middle one
SWING_AT_1M_MV = 1000.0       # photodiode swing with the LEDs on at 1 m (assumed)
AMBIENT_FULL_MV = 600.0       # baseline added by room light at ambient = 1.0 (assumed)
FLICKER_DEPTH = 0.3           # fluorescent lamps flicker at 100 Hz on 50 Hz mains
NOISE_MV = 40.0               # photodiode + amplifier noise, 1 sigma (assumed)
THRESHOLD_MV = 150.0          # B5: above this, GPIO 27 reads HIGH (assumed, fixed: no auto-zero)
# adaptive=True models the to-be B5 (AC coupling or an auto-zeroing comparator): the threshold
# sits halfway between the dark level and the lit level, whatever the room light.


class SimLink:
    def __init__(self, distance_m=1.0, ambient=0.0, blocked=False, half_bit_us=500, seed=None, adaptive=False):
        self.distance_m = distance_m
        self.ambient = ambient          # 0 = dark room, 1 = very bright room
        self.blocked = blocked          # something in the beam
        self.half_bit_us = half_bit_us
        self.adaptive = adaptive
        self.rng = random.Random(seed)

    def swing_mv(self):
        """B3: light falls off with the square of distance (point source)."""
        if self.blocked:
            return 0.0
        return SWING_AT_1M_MV / (self.distance_m ** 2)

    def run(self, levels, log=None, trace=None):
        """levels (K2) -> sampled GPIO 27 levels (K6), one per half-bit.
        Idle (LEDs off) is added before and after the frame, as on a real link."""
        t = log.timer() if log else None
        idle = [0] * 6
        tx = idle + levels + idle
        if log:   # B2: transistor switches the LEDs
            log.event(trace, "B2", 1, "led_driven",
                      {"half_bits": len(levels), "on_pct": round(100 * sum(levels) / max(1, len(levels)), 1)})
        swing = self.swing_mv()
        base = AMBIENT_FULL_MV * self.ambient
        if log:   # B3: what reaches the photodiode
            snr_db = 20 * math.log10(swing / NOISE_MV) if swing > 0 else -99.0
            log.event(trace, "B3", 1, "channel",
                      {"distance_cm": round(self.distance_m * 100), "ambient_pct": round(self.ambient * 100),
                       "blocked": int(self.blocked), "snr_db": round(snr_db, 1)})
        dt_s = self.half_bit_us * 1e-6 / SAMPLES_PER_HALF_BIT
        threshold = base + max(swing, 2 * NOISE_MV) / 2 if self.adaptive else THRESHOLD_MV
        sampled, min_v, max_v, n = [], 1e9, -1e9, 0
        for i, level in enumerate(tx):
            mid = None
            for s in range(SAMPLES_PER_HALF_BIT):
                ts = (i * SAMPLES_PER_HALF_BIT + s) * dt_s
                flicker = 1 + FLICKER_DEPTH * math.sin(2 * math.pi * 100 * ts)
                v = level * swing + base * flicker + self.rng.gauss(0, NOISE_MV)   # B4
                min_v, max_v = min(min_v, v), max(max_v, v)
                if s == SAMPLES_PER_HALF_BIT // 2:
                    mid = v
                n += 1
            sampled.append(1 if mid > threshold else 0)                             # B5
        if log:
            log.event(trace, "B4", 1, "pd_voltage",
                      {"swing_mv": round(swing), "baseline_mv": round(base), "min_mv": round(min_v), "max_mv": round(max_v)})
            flips = sum(1 for a, b in zip(tx, sampled) if a != b)
            log.event(trace, "B5", 1, "amp_out", {"threshold_mv": round(threshold), "adaptive": int(self.adaptive),
                                                  "wrong_levels": flips},
                      duration_ms=t())
        return sampled
