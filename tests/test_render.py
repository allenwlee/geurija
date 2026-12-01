import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import av
import numpy as np
from PIL import Image


class RenderTests(unittest.TestCase):
    def test_movie_moves_and_ends_at_the_still(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "trace.json"
            still = root / "trace.png"
            movie = root / "trace.mp4"
            source.write_bytes(subprocess.check_output(["geurija", "example"]))
            for output in (still, movie):
                subprocess.run(["geurija", "render", source, output, "--seconds", "1"], check=True)
            with av.open(str(movie)) as container:
                frames = [frame.to_ndarray(format="rgb24") for frame in container.decode(video=0)]
            self.assertEqual(len(frames), 30)
            # Observe movement in the token lane and compare the MP4 with the
            # independently rendered poster, allowing for video compression.
            with Image.open(still) as image:
                reference = np.asarray(image.convert("RGB"), dtype=float)
            self.assertEqual(reference.shape, (720, 1280, 3))
            lane = np.s_[180:620, 55:105]
            first = np.abs(frames[0][lane] - reference[lane])
            last = np.abs(frames[-1][lane] - reference[lane])
            self.assertLess(np.mean(last), np.mean(first))
            self.assertLess(np.mean(last), 3)
            # The unresolved delivery must never show a solid cyan diamond.
            for frame in frames:
                self.assertLess(int(frame[578, 80, 1]), 140)

    def test_method_view_keeps_the_source_key_when_both_pairs_arrive(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "scene.json"
            output = root / "method.mp4"
            source.write_bytes(subprocess.check_output(["geurija", "example", "lantern"]))
            subprocess.run(["geurija", "render", source, output], check=True)
            with av.open(str(output)) as video:
                self.assertEqual(video.streams.video[0].frames, 150)
                self.assertFalse(video.streams.audio)
                for index, frame in enumerate(video.decode(video=0)):
                    if index == 0:
                        first = frame.to_ndarray(format="rgb24")
                last = frame.to_ndarray(format="rgb24")

            def colored_pixels(frame, left, right, top, bottom, gold=False):
                red, green, blue = frame[top:bottom, left:right].astype(int).transpose(2, 0, 1)
                color = (red > 160) & (red - blue > 65) if gold else (green > 135) & (blue - red > 45)
                return np.count_nonzero(color)

            # The original key stays in its table. Both columns of each
            # destination row begin empty and acquire the owning key's color.
            for picture in (first, last):
                self.assertGreater(colored_pixels(picture, 80, 290, 315, 370), 40)
            for top in (492, 534):
                for left, gold in ((470, False), (850, True)):
                    self.assertLess(colored_pixels(first, left, left + 180, top, top + 35, gold), 10)
                    self.assertGreater(colored_pixels(last, left, left + 180, top, top + 35, gold), 40)

    @unittest.skipUnless(shutil.which("ffmpeg") and
                         (shutil.which("say") or shutil.which("espeak-ng") or shutil.which("espeak")),
                         "narrated export needs a local speech engine and FFmpeg")
    def test_narrated_export_contains_speech_across_thirty_seconds(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, movie = root / "trace.json", root / "detail.mp4"
            source.write_bytes(subprocess.check_output(["geurija", "example", "lantern"]))
            subprocess.run(["geurija", "render", source, movie, "--detail", "1"], check=True)
            with av.open(str(movie)) as exported:
                self.assertEqual(exported.streams.video[0].frames, 900)
                audio = np.concatenate([f.to_ndarray().ravel() for f in exported.decode(audio=0)])
                for third in np.array_split(audio, 3):
                    self.assertGreater(np.abs(third).max(), 0.02)

    def test_invalid_state_preserves_existing_output(self):
        example = json.loads(subprocess.check_output(["geurija", "example"]))
        example["steps"][0]["state"] = "pending"
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "trace.json"
            output = Path(directory) / "existing.png"
            source.write_text(json.dumps(example), encoding="utf-8")
            output.write_bytes(b"previous render")
            run = subprocess.run(["geurija", "render", source, output], capture_output=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn(b"pending", run.stderr)
            self.assertEqual(output.read_bytes(), b"previous render")
