import contextlib
import io
import unittest

from lookalikes import compare, main, printable

KAF, KEHEH = "\u0643", "\u06a9"
YEH, FARSI_YEH, ALEF_MAKSURA = "\u064a", "\u06cc", "\u0649"
BANK = "\u0628\u0646" + KAF  # بنك


class CompareTests(unittest.TestCase):
    def verdict(self, trusted, name):
        return compare(trusted, name)[0]

    def test_same_name(self):
        self.assertEqual(compare(BANK, BANK), ("same", []))

    def test_persian_kaf(self):
        verdict, reasons = compare(BANK, BANK.replace(KAF, KEHEH))
        self.assertEqual(verdict, "look-alike")
        self.assertEqual(reasons, ["letter 3: U+06A9 ARABIC LETTER KEHEH "
                                   "instead of U+0643 ARABIC LETTER KAF"])

    def test_farsi_yeh_depends_on_position(self):
        # In the middle of a word it has two dots, like yeh. At the end it has none.
        self.assertEqual(self.verdict("\u0628" + YEH + "\u062a", "\u0628" + FARSI_YEH + "\u062a"),
                         "look-alike")
        self.assertEqual(self.verdict("\u0639\u0644" + ALEF_MAKSURA, "\u0639\u0644" + FARSI_YEH),
                         "look-alike")
        self.assertEqual(self.verdict("\u0639\u0644" + YEH, "\u0639\u0644" + FARSI_YEH), "similar")

    def test_only_dots_differ(self):
        self.assertEqual(self.verdict(BANK, "\u062a\u0646" + KAF), "similar")

    def test_noon_is_only_like_beh_when_joined(self):
        self.assertEqual(self.verdict("\u0628\u062f\u0631", "\u0646\u062f\u0631"), "similar")
        self.assertEqual(self.verdict("\u062f\u0628", "\u062f\u0646"), "different")

    def test_hidden_characters(self):
        for hidden in ("\u0640", "\u200c", "\u202e", "\u064e"):
            verdict, reasons = compare(BANK, BANK[:1] + hidden + BANK[1:])
            self.assertEqual(verdict, "look-alike")
            self.assertTrue(reasons[0].startswith("hidden: U+"))

    def test_presentation_forms_are_the_same_letters(self):
        self.assertEqual(self.verdict(BANK, "\ufe91\ufee8\ufeda"), "same")

    def test_punycode_domain(self):
        fake = "xn--" + BANK.replace(KAF, KEHEH).encode("punycode").decode() + ".example"
        self.assertEqual(self.verdict(BANK + ".example", fake), "look-alike")

    def test_broken_punycode_does_not_crash(self):
        self.assertEqual(self.verdict(BANK, "xn--\u0628"), "different")
        self.assertEqual(self.verdict(BANK, "xn--999999999"), "different")

    def test_digits(self):
        self.assertEqual(self.verdict("\u0667", "\u06f7"), "look-alike")
        self.assertEqual(self.verdict("\u0664", "\u06f4"), "different")

    def test_unrelated_names(self):
        self.assertEqual(self.verdict(BANK, "\u0645\u062a\u062c\u0631"), "different")

    def test_direction_controls_are_escaped(self):
        self.assertEqual(printable("a\u202eb"), "a<U+202E>b")


class CommandTests(unittest.TestCase):
    def run_main(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            return main(list(args)), output.getvalue()

    def test_exit_codes(self):
        self.assertEqual(self.run_main("--trust", BANK, BANK)[0], 0)
        code, output = self.run_main("--trust", BANK, BANK.replace(KAF, KEHEH))
        self.assertEqual(code, 1)
        self.assertIn("KEHEH", output)


if __name__ == "__main__":
    unittest.main()
