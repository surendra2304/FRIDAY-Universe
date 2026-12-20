"""Original 120 BPM instrumental, generated locally without samples."""
import wave
import numpy as np


def score(path):
    rate = 48000
    audio = np.zeros(18 * rate)
    rng = np.random.default_rng(83)

    def hit(start, length, voice, level):
        start = round(start * rate)
        dst = audio[start:start + round(length * rate)]
        t = np.arange(len(dst)) / rate
        dst += level * voice(t) * np.minimum(t * 450, 1) * np.minimum((length - t) * 90, 1)

    tau = np.pi * 2
    for i in range(36):
        beat = i / 2
        if 10 <= beat < 11 or beat >= 17:
            continue
        root = (38, 38, 43, 45, 38, 41, 43, 45, 38)[i // 4]
        hz = 440 * 2 ** ((root - 69) / 12)
        hit(beat, .31, lambda t: np.sin(tau*(49*t - .92*np.exp(-t*88))) * np.exp(-13*t), .68)
        hit(beat+.04, .37, lambda t: np.tanh(2*np.sin(tau*hz*t))*np.exp(-5*t), .34)
        if i % 2:
            hit(beat, .17, lambda t: (rng.standard_normal(t.size)*.4+np.sin(tau*190*t))*np.exp(-22*t), .37)
        for offset in (.0, .277):
            hit(beat+offset, .068, lambda t: np.diff(rng.standard_normal(t.size+1))*np.exp(-56*t), .10)
        for ratio in (2, 2.38, 3):
            hit(beat+.275, .16, lambda t: np.sin(tau*hz*ratio*t)*np.exp(-14*t), .16)
        if i % 4 in (0, 3):
            for j, ratio in enumerate((4, 6, 4.76)):
                hit(beat+j*.125, .27, lambda t: np.sin(tau*hz*ratio*t+.65*np.sin(tau*hz*ratio*2*t))*np.exp(-10*t), .20)
    for start in (3.25, 10.1, 16.85):
        hit(start, .65, lambda t: np.sin(tau*(510*t-315*t*t))*np.exp(-4*t), .26)
    with wave.open(str(path), "wb") as wav:
        wav.setparams((1, 2, rate, 0, "NONE", ""))
        wav.writeframes((np.tanh(audio)*30000).astype("<i2").tobytes())
