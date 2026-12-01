"""Tests for check_text.py. Run from the skill folder:

    python3 -I scripts/test_check_text.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_text as ct  # noqa: E402


def categories(text):
    return ct.scan_patterns(text.splitlines())


def hits(text, category):
    return [h[2] for h in categories(text).get(category, [])]


class ExistingPatterns(unittest.TestCase):
    def test_english_inflated_significance(self):
        self.assertTrue(hits("The bridge serves as a testament to ambition.",
                             "EN: inflated significance"))

    def test_russian_pathos(self):
        self.assertTrue(hits("Проект играет ключевую роль в развитии региона.",
                             "RU: пафос и значимость"))


class EnglishStaging(unittest.TestCase):
    CAT = "EN: staging"

    def test_one_line_closer(self):
        self.assertTrue(hits("We shipped it in a week. Let that sink in.", self.CAT))

    def test_staged_run_up(self):
        self.assertTrue(hits("Here's the thing: nobody reads the wiki.", self.CAT))
        self.assertTrue(hits("Let's dive in.", self.CAT))

    def test_deep_sounding_saying(self):
        self.assertTrue(hits("At its core, this is about trust.", self.CAT))
        self.assertTrue(hits("The real question is whether teams adapt.", self.CAT))

    def test_arguing_with_no_one(self):
        self.assertTrue(hits("I'm not saying docs don't matter.", self.CAT))
        self.assertTrue(hits("To be clear, this is not a complaint.", self.CAT))

    def test_plain_sentence_not_flagged(self):
        self.assertFalse(hits("The team moved the meeting to Thursday.", self.CAT))
        self.assertFalse(hits("The clear part of the plan is the budget.", self.CAT))


class RussianStaging(unittest.TestCase):
    CAT = "RU: постановка"

    def test_closer(self):
        self.assertTrue(hits("Мы сделали это за неделю. Вдумайтесь.", self.CAT))
        self.assertTrue(hits("И это главное.", self.CAT))

    def test_run_up(self):
        self.assertTrue(hits("Дело в том, что никто не читает вики.", self.CAT))
        self.assertTrue(hits("Скажу честно: это было трудно.", self.CAT))

    def test_deep_saying(self):
        self.assertTrue(hits("По сути, вопрос в том, доверяем ли мы друг другу.", self.CAT))

    def test_arguing_with_no_one(self):
        self.assertTrue(hits("Я не говорю, что заметки не нужны.", self.CAT))
        self.assertTrue(hits("Кто-то возразит, что это долго.", self.CAT))

    def test_plain_sentence_not_flagged(self):
        self.assertFalse(hits("Встречу перенесли на четверг.", self.CAT))


class RepeatedOpenings(unittest.TestCase):
    def test_three_in_a_row(self):
        text = "She noted the door. She noted the lock on it. She filed both away."
        self.assertEqual(ct.repeated_openings(text), ["She"])

    def test_two_in_a_row_is_fine(self):
        text = "She noted the door. She noted the lock. Then the hall was empty."
        self.assertEqual(ct.repeated_openings(text), [])

    def test_markdown_list_ignored(self):
        text = "- We ship.\n- We test.\n- We write.\n"
        self.assertEqual(ct.repeated_openings(text), [])

    def test_russian(self):
        text = "Мы сделали план. Мы собрали команду. Мы запустили проект."
        self.assertEqual(ct.repeated_openings(text), ["Мы"])


if __name__ == "__main__":
    unittest.main()
