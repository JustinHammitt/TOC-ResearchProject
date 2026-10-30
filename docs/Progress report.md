# Progress report preparation notes

Project: CLI Automaton Visualizer  
Course: CS 6041 Theory of Computation  
Track: A — Build something  
Status as of: October 30, 2026  
Progress report deadline: November 1, 2026, at 11:59 PM Eastern

## Instructions for ChatGPT

Use the factual notes below to draft a two-page midway progress report in the
student's first-person voice. This file is source material for the write-up,
not a finished submission. Use clear, natural academic prose appropriate for
a graduate course. Keep the tone honest and concrete; avoid inflated claims.

The supplied project guidelines require the progress report to explain:

1. What has been done.
2. What has changed since the proposal.
3. What is not working.
4. What remains.

Organize the report around those questions. Explain enough theory to make the
progress understandable, while keeping implementation details proportional to
a two-page report. The guidelines specify ACM format for the final Track A
report; these notes do not establish a separate ACM requirement for the
progress report.

Do not describe the full application as finished. Do not invent development
dates, hours worked, personal learning experiences, completed literature reviews,
user feedback, benchmarks, or results from unimplemented algorithms. Distinguish
implemented functionality from plans. Code and tests were developed with Codex
assistance; do not imply the student independently wrote or personally verified
every part. The student should review the draft for accuracy before submission.

## Original proposal and motivation

The proposed project is a Python command-line automaton visualizer that takes
a regular expression and shows its conversion into an NFA, then a DFA, and
finally a minimized DFA. It will also trace strings through the machines.

The central question is: How can the conversion of regular expressions into
NFAs, DFAs, and minimized DFAs be represented in a command-line visualizer in
a way that makes each step easier to understand?

The proposal's motivation is to improve the student's own understanding of
automata construction while connecting Python and engineering skills with the
course's theory. A CLI fits the student's preference for working in shells.
The intended final interface uses rich text-based state and transition diagrams.

All core conversion algorithms must be implemented directly in this project.
The third-party Python package `automata-lib` may be used only to independently
validate results. It must not perform the application's core constructions.

The final deliverables remain a complete Python application, a public GitHub
repository with runtime instructions, a 4–5 page ACM-format report, and a
five-minute recorded demonstration. The current notes do not establish that
the public repository has been published.

## Work completed

A runnable first-stage prototype now implements regex → epsilon-NFA. It uses
Python's standard library and currently has no third-party runtime dependencies.

The implemented features are:

- A custom iterative regex parser that converts input into postfix notation.
- Thompson construction using fragments with one entry and one exit state.
- Epsilon closure and NFA simulation.
- A CLI that lists construction actions and renders transitions as text edges.
- String tracing that displays active states after each input character and
  reports acceptance or rejection.
- Input errors for malformed expressions and unsupported unescaped syntax.
- A README with usage instructions and a roadmap for subsequent milestones.

The supported regex subset includes literal characters, implicit concatenation,
union (`|`), grouping, Kleene star (`*`), and explicit epsilon (`ε`). Backslash
escapes make the next character literal. Character classes, wildcards, anchors,
and other extended regex features are outside the current grammar.

Thompson construction builds small fragments for literals and epsilon, then
connects them for concatenation, union, and repetition. Epsilon transitions
consume no input. During tracing, the machine tracks all reachable active states,
including states reached through epsilon transitions. A word is accepted if the
active set after consuming the entire word contains an accepting state.

The code is divided into parsing (`regex.py`), construction and simulation
(`nfa.py`), CLI output (`__main__.py`), and tests (`tests/test_nfa.py`).

## Demonstration and verification evidence

Run from the repository root:

```powershell
python -m automaton_visualizer '(a|b)*abb' --steps --trace 'aabb' --trace 'aba'
```

This expression describes words over `a` and `b` ending in `abb`. The observed
prototype output shows 10 construction actions and an NFA with 14 states.
It accepts `aabb` and rejects `aba`, displaying the active state sets along the
way. These are text edge listings and construction explanations, not animated
graph layouts.

Seven automated test methods pass on the student's native Python 3.14.7
interpreter. They cover:

- Language acceptance against an independent regex engine.
- Empty-word acceptance and epsilon cycles.
- Escaped literal characters.
- Malformed or unsupported expressions.
- Trace history and rejection of unknown input characters.
- Construction structure and transition references.
- CLI success and error handling.

The language comparison checks 10 selected patterns against all binary words
of lengths zero through six: 127 words per pattern, or 1,270 comparisons.
The independent oracle is Python's `re.fullmatch`, used only in tests on the
syntax shared by both implementations. The application does not delegate regex
parsing, construction, or string matching to `re` or `automata-lib`.

These checks provide bounded correctness evidence. They are not a proof of
equivalence for all strings, and no automata-lib validation has run yet.

## Changes since the proposal

The overall research question, CLI approach, and final conversion pipeline are
unchanged. Implementation has been staged: the first milestone establishes
regex parsing, NFA construction, and tracing before adding DFA conversion and
minimization.

The current interface uses plain `print()` output. Rich is not installed or
used by the application. Adding Rich for colors, tables, and stepwise display
is a possible presentation improvement; it is future work, not a completed
feature or an already selected dependency.

The initial independent checks use Python's regex engine. The proposal's
automata-lib verification remains planned and restricted to validation tooling.

## What is not working or remains limited

There are no known failing tests in the current NFA milestone. That should not
be presented as evidence that the whole project is complete or bug-free.

The full conversion pipeline does not yet run: DFA construction and minimization
have not been implemented. The CLI currently offers construction explanations
and edge listings rather than the richer diagrams or animated steps envisioned
in the proposal. The parser deliberately accepts a small regex language.
Independent automata-lib verification and assessment of the visualization's
educational clarity are also outstanding.

No specific unresolved implementation failure or measured performance problem
has been established. Do not invent one to fill the report's challenges section.
The current challenge is completing and explaining the remaining stages while
preserving correctness and keeping the CLI output readable.

## Remaining work and next steps

1. Implement reachable subset construction to convert epsilon-NFAs to DFAs.
   Preserve the mapping from each DFA state to its NFA subset so the CLI can
   explain epsilon closure, transitions, and newly discovered states.
2. Implement DFA minimization using partition refinement, informed by the
   proposed Hopcroft reference. Preserve the mapping from minimized states to
   DFA blocks and show why partitions split. Do not claim Hopcroft's complexity
   without an implementation that supports that bound.
3. Extend correctness checks across all three machines. Add automata-lib as
   an optional validation dependency, record its version, and keep its imports
   outside the runtime application.
4. Improve the CLI presentation and add stepwise playback. Evaluate Rich for
   readable colors and tables while retaining useful plain-text output.
5. Read and engage with the cited algorithm sources, prepare reproducible
   demonstrations, and write the final report on theory, design, verification,
   limitations, and lessons learned.

The remaining course deadlines are the recorded presentation on December 1,
peer comments on December 3, and final submission on December 4. These are
course deadlines, not promises that individual implementation stages have
already been scheduled or completed.

## Sources already listed in the proposal

- K. Thompson, “Regular expression search algorithm,” Communications of the
  ACM, vol. 11, no. 6, pp. 419–422, June 1968.
- J. E. Hopcroft, “An n log n algorithm for minimizing states in a finite
  automaton,” in Theory of Machines and Computations, 1971, pp. 189–196.
- C. Evans et al., “automata-lib,” Python Package Index.

These references were transcribed from the project materials. Do not claim
that a detailed reading or literature review has been completed. Verify citation
format and bibliographic details before preparing the final report.
