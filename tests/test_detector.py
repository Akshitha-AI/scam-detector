import unittest

from backend.detector import check


class DetectorNormalizationTests(unittest.TestCase):
    def test_rejects_non_string_messages(self):
        with self.assertRaisesRegex(TypeError, "message must be a string"):
            check(None)

    def test_joins_spaced_letters(self):
        result = check("K Y C update required now")
        self.assertGreaterEqual(result["score"], 30)

    def test_corrects_digit_letter_swaps(self):
        result = check("Share your 0TP now")
        self.assertIn("Asks for a secret code", result["reasons"])

        result = check("Your account is bl0cked; send the OTP now")
        self.assertIn("Threatens to cut off a service", result["reasons"])

    def test_romanized_delivery_fee_is_flagged(self):
        result = check("Parcel ka shulk abhi bhejo")
        self.assertIn("Requests a delivery fee", result["reasons"])

    def test_bank_otp_warning_is_not_a_request(self):
        result = check("Your bank OTP is 123456. Do not share it with anyone.")
        self.assertLess(result["score"], 30)
        self.assertNotIn("Asks for a secret code", result["reasons"])

    def test_hindi_scam_is_flagged(self):
        result = check("तुरंत केवाईसी अपडेट करें वरना खाता ब्लॉक होगा")
        self.assertGreaterEqual(result["score"], 30)

    def test_telugu_scam_is_flagged(self):
        result = check("ఇప్పుడే కేవైసీ వివరాలు పంపండి ఖాతా బ్లాక్ అవుతుంది")
        self.assertGreaterEqual(result["score"], 30)


if __name__ == "__main__":
    unittest.main()