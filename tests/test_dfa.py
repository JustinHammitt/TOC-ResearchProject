import itertools
import re
import subprocess
import sys
import unittest
from collections import deque

from automaton_visualizer import DFA, compile_regex, determinize, minimize


class PipelineTests(unittest.TestCase):
    def assert_equivalent(self, left, right):
        """Explore every reachable product pair, not just short input words."""
        pending = deque([(left.start, right.start)])
        seen = set(pending)
        self.assertEqual(left.alphabet, right.alphabet)
        while pending:
            a, b = pending.popleft()
            self.assertEqual(a in left.accepts, b in right.accepts)
            for symbol in left.alphabet:
                pair = (left.transitions[a, symbol], right.transitions[b, symbol])
                if pair not in seen:
                    seen.add(pair)
                    pending.append(pair)

    def assert_minimal(self, dfa):
        # Every distinct state pair must have some distinguishing suffix.
        for a, b in itertools.combinations(dfa.states, 2):
            pending = [(a, b)]
            seen = set(pending)
            distinguished = False
            while pending:
                x, y = pending.pop()
                if (x in dfa.accepts) != (y in dfa.accepts):
                    distinguished = True
                    break
                for symbol in dfa.alphabet:
                    pair = (dfa.transitions[x, symbol], dfa.transitions[y, symbol])
                    if pair not in seen:
                        seen.add(pair)
                        pending.append(pair)
            self.assertTrue(distinguished, (a, b))

    def test_pipeline_languages_and_minimality(self):
        patterns = ["a", "ab", "a|b", "ab|a", "a|ba", "a*", "(a|b)*abb", "(ab)*", "(a*)*", "a(b|a)*b"]
        for pattern in patterns:
            with self.subTest(pattern=pattern):
                nfa, _ = compile_regex(pattern)
                dfa, subsets, _ = determinize(nfa)
                minimal, blocks, _ = minimize(dfa)
                self.assert_equivalent(dfa, minimal)
                self.assert_minimal(minimal)
                self.assertEqual(set().union(*blocks.values()), dfa.states)
                for length in range(7):
                    for letters in itertools.product("ab", repeat=length):
                        word = "".join(letters)
                        expected = re.fullmatch(pattern, word) is not None
                        for machine in (nfa, dfa, minimal):
                            self.assertEqual(machine.accepts_word(word), expected, (pattern, word))
                        # Subset mapping must also agree at every trace position.
                        for active, state in zip(nfa.trace(word), dfa.trace(word)):
                            self.assertEqual(active, subsets[state] if state is not None else frozenset())

    def test_epsilon_and_traps(self):
        for pattern in ["ε", "ε*", "(ε|a)*", "aεb", r"\ε", r"\*"]:
            nfa, _ = compile_regex(pattern)
            dfa, _, _ = determinize(nfa)
            minimal, _, _ = minimize(dfa)
            self.assert_equivalent(dfa, minimal)
            self.assert_minimal(minimal)
            for word in ["", "a", "aa", "ab", "ε", "*", "z"]:
                self.assertEqual(nfa.accepts_word(word), minimal.accepts_word(word))
        dfa, subsets, _ = determinize(compile_regex("ab")[0])
        trap = next(state for state, subset in subsets.items() if not subset)
        for symbol in dfa.alphabet:
            self.assertEqual(dfa.transitions[trap, symbol], trap)
        self.assertEqual(dfa.trace("azb")[-2:], [None, None])

    def test_known_counts(self):
        for pattern, count in [("(a|b)*abb", 4), ("a|b", 3), ("a*", 1), ("(a|b)*", 1), ("ab", 4), ("ε", 1)]:
            machine, _, _ = minimize(determinize(compile_regex(pattern)[0])[0])
            self.assertEqual(len(machine.states), count, pattern)

    def test_empty_universal_unreachable_and_invalid(self):
        transitions = {(0, "a"): 1, (1, "a"): 0, (2, "a"): 2}
        for accepts in [frozenset(), frozenset({0, 1, 2})]:
            original = DFA(frozenset({0, 1, 2}), frozenset("a"), transitions, 0, accepts)
            minimal, blocks, _ = minimize(original)
            self.assert_equivalent(original, minimal)
            self.assertEqual(len(minimal.states), 1)
            self.assertEqual(blocks, {0: frozenset({0, 1})})
        with self.assertRaises(ValueError):
            minimize(DFA(frozenset({0}), frozenset("a"), {}, 0, frozenset()))

    def test_generated_dfas(self):
        # Exhaust all total two-state binary DFAs and accepting-state choices.
        keys = list(itertools.product(range(2), "ab"))
        for targets in itertools.product(range(2), repeat=4):
            for flags in itertools.product([False, True], repeat=2):
                original = DFA(frozenset(range(2)), frozenset("ab"), dict(zip(keys, targets)), 0,
                               frozenset(i for i, flag in enumerate(flags) if flag))
                minimal, _, _ = minimize(original)
                self.assert_equivalent(original, minimal)
                self.assert_minimal(minimal)

    def test_cli_stages(self):
        for stage in ["nfa", "dfa", "min", "all"]:
            result = subprocess.run([sys.executable, "-m", "automaton_visualizer", "(a|b)*abb", "--stage", stage, "--steps", "--trace", "aabb", "--trace", "aba"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("14 NFA states -> 5 DFA states -> 4 minimized DFA states", result.stdout)
            self.assertIn("ACCEPT / ACCEPT / ACCEPT", result.stdout)
            self.assertIn("REJECT / REJECT / REJECT", result.stdout)


if __name__ == "__main__":
    unittest.main()
