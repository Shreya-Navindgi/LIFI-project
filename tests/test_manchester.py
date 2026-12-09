"""Contract tests K1, K2, K6, K7 and the error cases. No hardware needed.
Run: python -m pytest tests"""
import json
import tempfile
import unittest

import manchester
import link
from channel_sim import SimLink
from receiver import decode_samples


class Contracts(unittest.TestCase):
    def test_k1_rejects_non_ascii(self):
        with self.assertRaises(ValueError):
            manchester.text_to_bits("HIé")
        with self.assertRaises(ValueError):
            manchester.text_to_bits("line\nbreak")

    def test_k2_encode_H(self):
        # 'H' = 0x48 = 01001000; 1 = LOW,HIGH and 0 = HIGH,LOW (report p. 15)
        levels = manchester.encode(manchester.text_to_bits("H"))
        pairs = ["".join("HL"[1 - v] for v in levels[i:i + 2]) for i in range(0, 16, 2)]
        self.assertEqual(pairs, ["HL", "LH", "HL", "HL", "LH", "HL", "HL", "HL"])

    def test_k2_every_bit_has_a_mid_transition(self):
        levels = manchester.encode(manchester.frame("Hello World"))
        self.assertTrue(all(levels[i] != levels[i + 1] for i in range(0, len(levels), 2)))
        self.assertEqual(sum(levels), len(levels) // 2)          # always 50 % light: no data-dependent flicker

    def test_k6_decode_from_samples(self):
        # GPIO 27 samples as the receiver sees them: idle LOW, then the frame
        samples = [0, 0, 0] + manchester.encode(manchester.frame("HI")) + [0, 0, 0]
        text, info = decode_samples(samples, 500)
        self.assertEqual(text, "HI")
        self.assertEqual(info["invalid"], 0)

    def test_k7_roundtrip_hello_world(self):
        text, info = manchester.decode(manchester.encode(manchester.frame("Hello World")))
        self.assertEqual(text, "Hello World")
        self.assertEqual(info["errors"], 0)


class Errors(unittest.TestCase):
    def test_empty_input(self):
        self.assertEqual(manchester.text_to_bits(""), [])
        text, info = decode_samples([], 500)
        self.assertIsNone(text)
        self.assertEqual(info["reason"], "no_signal")

    def test_invalid_pair_is_counted(self):
        levels = manchester.encode(manchester.frame("HI"))
        levels[40], levels[41] = 1, 1                              # a HIGH-HIGH pair inside the start byte region
        bits, invalid = manchester.decode_pairs(levels)
        self.assertEqual(invalid, [20])
        self.assertIsNone(bits[20])

    def test_broken_input_garbled_char_shows_question_mark(self):
        levels = manchester.encode(manchester.frame("HI"))
        k = 2 * (8 + 8 + 8 + 2)                                    # inside the first character
        levels[k], levels[k + 1] = 0, 0
        text, info = manchester.decode(levels)
        self.assertEqual(text, "?I")
        self.assertEqual(info["errors"], 1)

    def test_late_start_still_syncs_on_start_byte(self):
        # receiver misses the first 3 preamble bits: the start byte still marks the message
        levels = manchester.encode(manchester.frame("HI"))[6:]
        text, _ = manchester.decode(levels)
        self.assertEqual(text, "HI")


class SimulatedLink(unittest.TestCase):
    def run_link(self, *args):
        with tempfile.TemporaryDirectory() as tmp:
            code = link.main(list(args) + ["--log", f"{tmp}/f.jsonl"])
            events = [json.loads(l)["event"] for l in open(f"{tmp}/f.jsonl")]
        return code, events

    def test_f1_one_metre_dark_room(self):
        code, events = self.run_link("HI", "--distance", "1.0")
        self.assertEqual(code, 0)
        self.assertIn("message_decoded", events)

    def test_f3_blocked_beam(self):
        code, events = self.run_link("HI", "--blocked")
        self.assertEqual(code, 1)
        self.assertIn("no_signal", events)

    def test_f2_bright_room_breaks_fixed_threshold(self):
        code, events = self.run_link("HI", "--ambient", "0.6")
        self.assertEqual(code, 1)
        self.assertIn("invalid_symbol", events)


if __name__ == "__main__":
    unittest.main()
