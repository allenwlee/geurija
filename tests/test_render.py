import json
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
