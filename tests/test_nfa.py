import itertools
import re
import subprocess
import sys
import unittest

from automaton_visualizer import compile_regex


class ConstructionTests(unittest.TestCase):
    def test_languages_against_independent_regex_engine(self):
        # Bounded differential checks are evidence, not a proof of equivalence.
        patterns = ["a", "ab", "a|b", "ab|a", "a|ba", "a*", "(a|b)*abb", "(ab)*", "(a*)*", "a(b|a)*b"]
        for pattern in patterns:
            nfa, _ = compile_regex(pattern)
            for length in range(7):
                for letters in itertools.product("ab", repeat=length):
                    word = "".join(letters)
                    with self.subTest(pattern=pattern, word=word):
                        self.assertEqual(nfa.accepts_word(word), re.fullmatch(pattern, word) is not None)

    def test_epsilon_and_cycles(self):
        for pattern in ["ε", "ε*", "(ε|a)*", "(a*)*"]:
            nfa, _ = compile_regex(pattern)
            self.assertTrue(nfa.accepts_word(""))
            self.assertEqual(nfa.epsilon_closure(nfa.epsilon_closure({nfa.start})), nfa.epsilon_closure({nfa.start}))
        nfa, _ = compile_regex("aεb")
        self.assertTrue(nfa.accepts_word("ab"))
        self.assertFalse(nfa.accepts_word("a"))

    def test_escaped_literals(self):
        for literal in "|*()ε.+?[]{}^$ \\":
            nfa, _ = compile_regex("\\" + literal)
            self.assertTrue(nfa.accepts_word(literal))
            self.assertFalse(nfa.accepts_word(""))

    def test_invalid_patterns(self):
        for pattern in ["", "()", "a|", "|a", "a||b", "*a", "(a", "a)", "a(|b)", "a\\", "a+", "[ab]", "a b"]:
            with self.subTest(pattern=pattern), self.assertRaises(ValueError):
                compile_regex(pattern)

    def test_trace_and_unknown_symbol(self):
        nfa, _ = compile_regex("ab")
        self.assertEqual(len(nfa.trace("ab")), 3)
        self.assertTrue(nfa.trace("ab")[-1] & nfa.accepts)
        self.assertEqual(nfa.trace("acb")[-2:], [frozenset(), frozenset()])

    def test_fragment_structure(self):
        nfa, steps = compile_regex("(a|b)*abb")
        self.assertEqual(len(nfa.states), 14)
        self.assertEqual(len(steps), 10)
        self.assertEqual(nfa.alphabet, {"a", "b"})
        for (source, symbol), targets in nfa.transitions.items():
            self.assertIn(source, nfa.states)
            self.assertTrue(targets <= nfa.states)
            self.assertTrue(symbol is None or symbol in nfa.alphabet)

    def test_cli(self):
        result = subprocess.run([sys.executable, "-m", "automaton_visualizer", "a*", "--steps", "--trace", "", "--trace", "b"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ACCEPT", result.stdout)
        self.assertIn("REJECT", result.stdout)
        invalid = subprocess.run([sys.executable, "-m", "automaton_visualizer", "a|"], capture_output=True, text=True)
        self.assertEqual(invalid.returncode, 2)
        self.assertNotIn("Traceback", invalid.stderr)


if __name__ == "__main__":
    unittest.main()
