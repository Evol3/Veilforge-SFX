"""Mux each sprite-synced sound with its Veilforge-Attacks preview.gif into review/sync/<name>.mp4.
The GIF plays once at its own fps; the sound starts at frame 0. review/sync is not committed.
Usage: python tools/sync_preview.py
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import build_sprites as bs

OUT = os.path.join(bs.ROOT, "review", "sync")
os.makedirs(OUT, exist_ok=True)
for key in bs.SPRITES:
    sprite = "beams/radiant-beam" if key.endswith("sustain-loop") else key
    gif = os.path.join(bs.ATT, sprite, "preview-dark.gif")
    wav = os.path.join(bs.ROOT, key, "sound.wav")
    if not os.path.exists(gif):
        continue
    out = os.path.join(OUT, key.replace("/", "__") + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", gif, "-i", wav,
                    "-filter_complex", "[0:v]scale=iw*2:ih*2:flags=neighbor,tpad=stop_mode=clone:stop_duration=1.5,format=yuv420p[v]",
                    "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-c:a", "aac", "-shortest", out], check=True)
    print(out)
