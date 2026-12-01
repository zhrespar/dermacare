"""
DermaCare Wrinkle input and output utility tests.

These tests do not download model weights.
"""

import unittest

import numpy as np

from ml.inference.wrinkle_inference import (

    WrinklePredictor,

    create_overlay
)


class WrinkleUtilityTests(unittest.TestCase):

    def test_valid_rgb(self):

        rgb = np.zeros(

            (1024, 1024, 3),

            dtype=np.uint8
        )

        result = WrinklePredictor.validate_rgb(rgb)

        self.assertEqual(
            result.shape,
            (1024, 1024, 3)
        )

    def test_invalid_resolution(self):

        rgb = np.zeros(

            (512, 512, 3),

            dtype=np.uint8
        )

        with self.assertRaises(ValueError):

            WrinklePredictor.validate_rgb(rgb)

    def test_invalid_dtype(self):

        rgb = np.zeros(

            (1024, 1024, 3),

            dtype=np.float32
        )

        with self.assertRaises(ValueError):

            WrinklePredictor.validate_rgb(rgb)

    def test_empty_overlay(self):

        rgb = np.zeros(

            (1024, 1024, 3),

            dtype=np.uint8
        )

        mask = np.zeros(

            (1024, 1024),

            dtype=bool
        )

        overlay = create_overlay(rgb, mask)

        np.testing.assert_array_equal(
            rgb, overlay
        )

    def test_overlay_preserves_background(self):

        rgb = np.zeros(

            (1024, 1024, 3),

            dtype=np.uint8
        )

        mask = np.zeros(

            (1024, 1024),

            dtype=bool
        )

        mask[100:110, 100:110] = True

        overlay = create_overlay(rgb, mask)

        self.assertTrue(
            np.any(overlay[mask] > 0)
        )

        np.testing.assert_array_equal(

            overlay[~mask],

            rgb[~mask]
        )


if __name__ == "__main__":

    unittest.main()
