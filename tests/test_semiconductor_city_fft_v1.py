import json
import tempfile
import unittest
from pathlib import Path

from tools.semiconductor_city_fft.semiconductor_city_fft import (
    analyze_image,
    batch_analyze,
    compare_images,
    fft1,
    fft2_power,
    pgm_bytes,
    png_bytes,
    read_grayscale,
)


class SemiconductorCityFFT(unittest.TestCase):
    def test_fft_impulse_is_flat(self):
        values = fft1([1, 0, 0, 0, 0, 0, 0, 0])
        self.assertTrue(all(abs(value - 1) < 1e-9 for value in values))

    def test_pgm_round_trip(self):
        pixels = [0, 64, 128, 255]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.pgm"
            path.write_bytes(pgm_bytes(pixels, 2))
            self.assertEqual(read_grayscale(path)[:3], (2, 2, pixels))

    def test_png_round_trip(self):
        pixels = [0, 64, 128, 255]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.png"
            path.write_bytes(png_bytes(pixels, 2))
            self.assertEqual(read_grayscale(path)[:3], (2, 2, pixels))

    def test_constant_image_has_no_non_dc_power(self):
        power, mean = fft2_power([17] * 64, 8)
        self.assertEqual(mean, 17)
        self.assertAlmostEqual(sum(power[1:]), 0.0, places=8)

    def test_analysis_preserves_source_hash_and_denies_claim(self):
        pixels = []
        for y in range(16):
            for x in range(16):
                pixels.append(255 if (x // 2) % 2 else 32)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "micrograph.pgm"
            source.write_bytes(pgm_bytes(pixels, 16))
            record = analyze_image(source, root / "out", target_size=16, label="test_lines")
            self.assertFalse(record["claim_allowed"])
            self.assertEqual(record["source"]["source_bytes"], source.stat().st_size)
            self.assertTrue((root / "out" / "fft_power_log.png").exists())
            saved = json.loads((root / "out" / "analysis.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["schema"], "rll.semiconductor_city_fft.v1")
            self.assertEqual(saved["processed"]["fft"]["frequency_units"], "cycles/pixel")

    def test_compare_is_screening_not_reconfiguration_proof(self):
        before = [0] * 16
        after = [255 if index == 5 else 0 for index in range(16)]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            before_path = root / "before.pgm"
            after_path = root / "after.pgm"
            before_path.write_bytes(pgm_bytes(before, 4))
            after_path.write_bytes(pgm_bytes(after, 4))
            record = compare_images(before_path, after_path, root / "comparison", target_size=4)
            self.assertFalse(record["claim_allowed"])
            self.assertEqual(record["interpretation"]["status"], "SCREENING_ONLY_IMAGE_CHANGE_NOT_CIRCUIT_TOPOLOGY")
            self.assertGreater(record["delta"]["mean_abs_gray_delta"], 0)

    def test_batch_manifest_preserves_per_file_scope(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inputs = root / "inputs"
            inputs.mkdir()
            (inputs / "gate.pgm").write_bytes(pgm_bytes([0, 255, 0, 255], 2))
            (inputs / "not_an_image.txt").write_text("not an image\n", encoding="utf-8")
            manifest = batch_analyze(inputs, root / "out", target_size=2)
            self.assertFalse(manifest["claim_allowed"])
            self.assertEqual(len(manifest["files"]), 1)
            self.assertEqual(manifest["files"][0]["status"], "PROCESSED")
            self.assertTrue((root / "out" / "batch_manifest.json").exists())


if __name__ == "__main__":
    unittest.main()
