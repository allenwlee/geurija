"""Time three narrated beats to thirty seconds with a local system voice."""

import shutil
import subprocess
import wave
from pathlib import Path


def _run(command):
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise ValueError(f"{Path(command[0]).name} failed: {result.stderr.strip()}")


def make_voice(lines, root):
    say = shutil.which("say")
    espeak = shutil.which("espeak-ng") or shutil.which("espeak")
    if not (say or espeak):
        raise ValueError("Detail 1 needs macOS say or eSpeak NG for local narration")
    chunks = []
    for i, line in enumerate(lines):
        script = root / f"beat-{i}.txt"
        sound = root / f"beat-{i}.wav"
        script.write_text(line, encoding="utf-8")
        if say:
            _run([say, "--file-format=WAVE", "--data-format=LEI16@22050", "-r", "153",
                  "-o", str(sound), "-f", str(script)])
        else:
            _run([espeak, "-s", "153", "-w", str(sound), "-f", str(script)])
        with wave.open(str(sound)) as audio:
            if (audio.getframerate(), audio.getnchannels(), audio.getsampwidth()) != (22050, 1, 2):
                raise ValueError("The speech engine must supply mono 22.05 kHz PCM audio")
            chunks.append(audio.readframes(audio.getnframes()))
    # Exactly 735 samples per picture frame at 30 fps. Keep each sentence
    # intact and distribute spare time across the three reading holds.
    frames = [(len(chunk) // 2 + 734) // 735 for chunk in chunks]
    spare = 900 - sum(frames)
    if spare < 0:
        raise ValueError("The narration exceeds 30 seconds. Shorten the three spoken beats.")
    for i in range(3):
        frames[i] += spare // 3 + (i < spare % 3)
    soundtrack = root / "voice.wav"
    with wave.open(str(soundtrack), "wb") as audio:
        audio.setparams((1, 2, 22050, 0, "NONE", "not compressed"))
        for chunk, length in zip(chunks, frames):
            audio.writeframes(chunk.ljust(length * 735 * 2, b"\x00"))
    return soundtrack, frames


def mux(movie, soundtrack, destination):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise ValueError("Narrated MP4 export needs ffmpeg on PATH")
    _run([ffmpeg, "-loglevel", "error", "-i", str(movie), "-i", str(soundtrack),
          "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
          "-movflags", "+faststart", str(destination)])
