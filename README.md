# CLI Automaton Visualizer

CS 6041 Track A project: explain regular expression → NFA → DFA → minimized
DFA constructions in a Python command-line application, with string tracing.

The CLI implements the complete regex → epsilon-NFA → DFA → minimized DFA
pipeline, with construction explanations, text transitions, state mappings,
and string tracing on all three machines. Output is deterministic plain text
suited to a screen-recorded demonstration. No literal animation is required.

## Run

Use Python 3.10 or newer from the repository root. No third-party packages are
required for the current application or tests. On Windows, `py` can replace
`python` when Python is installed through the launcher.

```powershell
python -m automaton_visualizer '(a|b)*abb' --steps --trace 'aabb' --trace 'aba'
python -m automaton_visualizer 'a*' --trace ''
python -m automaton_visualizer '(a|b)*abb' --stage min --steps --trace aabb --trace aba
python -m unittest discover -s tests -v
```

Some older PowerShell versions drop empty native command arguments. If tracing
the empty word fails in that shell, use `--trace=` instead of `--trace ''`.

`--steps` explains fragment construction. Edges use `eps` for transitions that
consume no input and quoted labels for literal characters. Each string trace
starts with the epsilon closure and shows the active set after each character.
Acceptance means the final set contains an accepting state. Unknown characters
produce an empty active set and rejection. Matching always covers the entire word.

By default all three machines are displayed. Use `--stage nfa`, `--stage dfa`,
or `--stage min` to focus on one stage during the recording. `--steps` also
explains subset construction and partition refinement. DFA states (`D0`, etc.)
map to NFA state subsets (`q0`, etc.); minimized states (`M0`, etc.) map to
blocks of DFA states. An empty subset is a rejecting trap. Unknown input
symbols are rejected, with `DEAD` displayed in deterministic traces.

For `(a|b)*abb`, the pipeline produces **14 → 5 → 4 states**. The minimized
machine merges DFA states D0 and D2 while preserving the language of words
ending in `abb`. Both accepted and rejected traces conclude with a comparison
of all three machines. Run `./demo.ps1` for a guided five-minute recording
sequence; press Enter to advance between examples.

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
- `automaton_visualizer/dfa.py`: reachable subset construction, total DFA
  simulation, and Moore-style partition refinement with unreachable-state removal.
- `automaton_visualizer/__main__.py`: CLI rendering and input handling.
- `tests/test_nfa.py`: language, parser, structural, trace, and CLI checks.
- `tests/test_dfa.py`: full-pipeline comparisons, trap/epsilon cases, known
  minimal state counts, exact DFA product equivalence, and distinguishability.

Minimization repeatedly splits accepting/rejecting blocks by destination-block
signatures until stable. This is **Moore-style refinement, not Hopcroft's
worklist algorithm**; we do not claim Hopcroft's O(n log n) bound. DFA conversion
can produce exponentially many states relative to the NFA; use short examples
for the presentation.

All core algorithms are implemented directly here. Neither `automata-lib` nor
Python's `re` implements application behavior. Tests use `re.fullmatch` only as
an independent oracle on the overlapping syntax, exhaustively checking binary
words through length six for selected patterns. Bounded checks do not establish
equivalence for all strings. The pipeline tests make 3,810 acceptance comparisons
(10 patterns × 127 words × 3 machines). For those DFA/minimized-DFA pairs,
product-state exploration additionally checks exact language equivalence, and
pair exploration checks that every pair of minimized states is distinguishable.
All 64 total two-state binary DFAs with every accepting-state choice are also
checked for equivalence and minimality. These tests are project-owned validation;
third-party automata-lib validation remains future work.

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

Implementation assistance: the code, tests, and accompanying documentation
were developed with OpenAI Codex. Review and understand the algorithms before
using them in the course submission, and include required acknowledgments.
