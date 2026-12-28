import unittest

from backend.detector import analyze


class DetectorTests(unittest.TestCase):
    def test_secret_request_is_high_risk(self):
        result = analyze("Urgent! Send your OTP and password now or your account will be blocked.")
        self.assertGreaterEqual(result["score"], 70)
        self.assertEqual(result["level"], "High risk")

    def test_safety_warning_is_low_risk(self):
        result = analyze("Reminder: never share your OTP or password with anyone.")
        self.assertLess(result["score"], 35)

    def test_prize_and_link_are_detected(self):
        result = analyze("You won a prize. Claim it at https://example.test")
        self.assertTrue(any(item["name"] == "prize" for item in result["matches"]))
        self.assertTrue(any(item["name"] == "link" for item in result["matches"]))
        self.assertGreaterEqual(result["score"], 35)

    def test_safe_message_has_no_matches(self):
        result = analyze("Your dentist appointment is tomorrow at 10 AM.")
        self.assertEqual(result["matches"], [])
        self.assertEqual(result["score"], 0)


if __name__ == "__main__":
    unittest.main()
