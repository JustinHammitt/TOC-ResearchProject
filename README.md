# CLI Automaton Visualizer

CS 6041 Track A project: explain regular expression → NFA → DFA → minimized
DFA constructions in a Python command-line application, with string tracing.

The first milestone implements regex parsing, Thompson epsilon-NFA construction,
construction explanations, text transition diagrams, and NFA string tracing.
DFA conversion, minimization, animation, and automata-lib validation are still
planned. This is an initial implementation, not the complete final deliverable.

## Run

Use Python 3.10 or newer from the repository root. No third-party packages are
required for the current application or tests. On Windows, `py` can replace
`python` when Python is installed through the launcher.

```powershell
python -m automaton_visualizer '(a|b)*abb' --steps --trace 'aabb' --trace 'aba'
python -m automaton_visualizer 'a*' --trace ''
python -m unittest discover -s tests -v
```

Some older PowerShell versions drop empty native command arguments. If tracing
the empty word fails in that shell, use `--trace=` instead of `--trace ''`.

`--steps` explains fragment construction. Edges use `eps` for transitions that
consume no input and quoted labels for literal characters. Each string trace
starts with the epsilon closure and shows the active set after each character.
Acceptance means the final set contains an accepting state. Unknown characters
produce an empty active set and rejection. Matching always covers the entire word.

## Supported regex syntax

| Syntax | Meaning |
| --- | --- |
| `a`, `b`, other ordinary characters | One literal character |
| `ab` | Concatenation |
| `a\|b` | Union (`a` or `b`) |
| `a*` | Zero or more repetitions |
| `(ab)*` | Grouping |
| `ε` | Empty word |
| `\*`, `\|`, `\ε`, `\\` | Literal star, bar, epsilon character, backslash |

Precedence is star, then concatenation, then union. Empty expressions, groups,
and branches are rejected: write `ε` explicitly. Repeated stars are permitted
and mean repeated Kleene closure. Escape whitespace and reserved characters
`.+?[]{}^$` to use them literally. Wildcards, character classes, anchors,
shorthands such as `\d`, and other Python regex extensions are not supported;
an escape always means the following character literally (`\d` means `d`).

## Implementation and verification boundary

- `automaton_visualizer/regex.py`: iterative parsing to postfix notation.
- `automaton_visualizer/nfa.py`: Thompson fragments, epsilon closure, simulation.
- `automaton_visualizer/__main__.py`: CLI rendering and input handling.
- `tests/test_nfa.py`: language, parser, structural, trace, and CLI checks.

All core algorithms are implemented directly here. Neither `automata-lib` nor
Python's `re` implements application behavior. Tests use `re.fullmatch` only as
an independent oracle on the overlapping syntax, exhaustively checking binary
words through length six for selected patterns. Bounded checks do not establish
equivalence for all strings. Later, automata-lib (a third-party package, not a
Python built-in) will live exclusively in optional validation tooling.

## Project sources and remaining work

See [the roadmap](docs/ROADMAP.md) and the original proposal and guidelines in
`docs/`. The proposal cites these algorithm references; a detailed reading and
implementation comparison is still needed for the final report:

- K. Thompson, “Regular expression search algorithm,” Communications of the
  ACM, 11(6), pp. 419–422, 1968.
- J. E. Hopcroft, “An n log n algorithm for minimizing states in a finite
  automaton,” Theory of Machines and Computations, pp. 189–196, 1971.
- C. Evans et al., “automata-lib,” Python Package Index (proposal reference;
  optional future verification dependency).

Implementation assistance: the initial code, tests, and accompanying Markdown
were developed with OpenAI Codex. Review and understand the algorithms before
using them in the course submission, and include required acknowledgments.
