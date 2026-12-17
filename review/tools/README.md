# review/tools

Independent analysis tools used by Sound Check. They only read sound files and sprite meta.json; they write only under review/.

## Setup
Python venv with numpy, scipy, soundfile, pyloudnorm, librosa, matplotlib (on this box: /workspace/soundcheck-venv). ffmpeg is available for ad hoc checks.

## sc_analyze.py
    /workspace/soundcheck-venv/bin/python review/tools/sc_analyze.py \
        --sfx /workspace/Veilforge-SFX --attacks /workspace/Veilforge-Attacks \
        --out review/sc-batch-01 --specdir review/spectrograms

Per sound.wav (all category folders, recursive):
- format (sample rate, channels, subtype), duration, type, category
- integrated LUFS (pyloudnorm; null under 400 ms), max momentary loudness (loudest 400 ms K-weighted window, works for short files), true peak (4x oversampled), RMS, crest factor, DC, clipped samples
- audible start, attack time to envelope peak, envelope peak time, active duration (-40 dB)
- band energy shares: sub 20-60, low 60-250, low-mid/mud 250-500, mid 500-2k, presence 2-5k, air 5-20 kHz; spectral centroid; 85% rolloff
- stereo correlation and mono fold-down loss
- phone-speaker simulation: 4th-order HPF 300 Hz + 4th-order LPF 8 kHz; energy retained (%), loudness drop (LU)
- onsets (librosa spectral flux) and envelope peaks (time, level dB rel peak, prominence)
- ring_tonal_persistence: share of 1.5-9 kHz energy in narrow peaks persisting >= 120 ms (metal-ring proxy; tonal notes/pads also score), plus 1.5-9 kHz share
- loops: seam sample jump vs p99 difference, 50 ms head/tail RMS difference, seam spectral flux vs median
- OGG duration, true peak, integrated LUFS
- sprite sync: reads the sprite's meta.json in Veilforge-Attacks, converts anticipation/peak/hits/pulse frames to seconds with the sprite fps, and reports the nearest onset/envelope peak and delta in ms
- provenance: licence and source strings from meta.json

Outputs in --out: metrics.json (full detail, includes reviewed commit), metrics.csv (compact), similarity.json (all pairs sorted by MFCC distance; also mel-shape and chroma distance), overview_N.png (full vs phone spectrograms).
Spectrograms: one PNG per sound in --specdir, named category__name.png, with waveform + envelopes, full spectrogram and phone-sim spectrogram; green dashed = sprite sync frames, cyan dotted = detected onsets.

## Reading the numbers
See review/criteria.md for thresholds. Compare roles on max momentary loudness, not integrated LUFS. Treat ring_tonal_persistence as a flag to inspect the spectrogram, not a verdict.

## Known fix (batch-02)
`momentary_max` used to apply K-weighting across channels (lfilter's default last axis). It now filters along time with `axis=0`. Before the fix, (samples, channels) files read wrong by up to about 7 LU depending on the spectrum. See the erratum in review/batch-01.md. The tool also reads variant files (`sound_NN.wav`) and keys them as `<folder>/sound_NN`.
