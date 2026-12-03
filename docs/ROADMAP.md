# Project scope and milestones

The proposal selects Track A: a Python CLI automaton visualizer. The research
question is how CLI representations can make the regex → NFA → DFA → minimized
DFA pipeline easier to understand. Core algorithms must be our own; automata-lib
is permitted only for independent verification.

## 1. NFA foundation (initial implementation)

- Parse a documented regular-expression subset with useful errors.
- Construct epsilon-NFAs using Thompson fragments.
- Explain construction actions and display transition edges.
- Trace input strings through epsilon closures and report acceptance.
- Test known languages, empty words, epsilon cycles, malformed syntax, and CLI behavior.

## 2. Determinization

Implemented December 2: reachable epsilon-closed subsets, total transitions,
subset mappings, construction explanations, and DFA tracing.

Implement reachable subset construction. Preserve the mapping from DFA states
to NFA subsets so each conversion step is explainable. Include the empty subset
as a trap state when needed to make the DFA total over its alphabet. Compare
NFA and DFA acceptance, including empty input and symbols outside the alphabet.

## 3. Minimization

Implemented December 2 using Moore-style transition-signature refinement,
including unreachable-state removal, block mappings, split explanations, and
minimized-machine tracing. This replaces the proposed Hopcroft implementation;
the simpler refinement makes each split easy to explain in the CLI. Hopcroft's
complexity is not claimed. The paragraph below records the original plan.

Read Hopcroft's paper and implement partition refinement with documented
invariants. Remove unreachable states, distinguish accepting from nonaccepting
states, and explain every split. Preserve the mapping from minimized states to
DFA blocks. Test empty/universal languages and machines with equivalent states.
Do not claim Hopcroft's complexity unless the implementation supports it.

## 4. Independent verification

Current evidence: 13 passing tests, 3,810 pipeline acceptance comparisons with
Python re, exact DFA/minimized-DFA product equivalence on selected cases, and
pairwise distinguishability checks. Tests also cover all 64 total two-state
binary DFAs and accepting-state choices. automata-lib integration is outstanding.

Add automata-lib only as an optional validation dependency, with a recorded
version. Translate our transition structures into its representations. Compare
acceptance, determinization, and minimized state counts. Validate regex parsing
independently where syntax overlaps; converting our NFA alone cannot detect all
parser/construction errors. Use exact equivalence checks where available, and
clearly label bounded string enumeration as such. Store reproducible cases and
results; keep validation imports outside the runtime application.

## 5. CLI presentation and submission

The complete pipeline is now demo-ready in deterministic text. `--stage` focuses
the output, `--steps` explains the conversions, and `demo.ps1` supplies a paced
recording sequence. Literal animation is outside the current CLI scope. The
final report, source-paper discussion, and educational evaluation remain open.

Add stepwise playback/animation and improve diagrams after the algorithms are
verified. Keep deterministic plain-text output for tests and redirected output.
Prepare demo inputs showing union, loops, determinization, merging, and rejection.
Write the report with theory, design, verification evidence, limitations, and
lessons learned. Reading the source papers and evaluating the clarity of the
visualization remain required work; automated tests do not address those goals.

## Course deliverables

Dates below come from the supplied guidelines; all deadlines are 11:59 PM Eastern.

| Due | Deliverable |
| --- | --- |
| September 27 | One-page proposal (present in this repository) |
| November 1 | Two-page honest progress report |
| December 1 | Five-minute recorded demo; link in presentation forum |
| December 3 | Substantive comments on two classmates' presentations |
| December 4 | Final 4–5 page ACM-format report and runnable repository |

The progress report should distinguish the implemented NFA milestone from the
remaining conversions and validation. `Progress report.md` contains factual
preparation notes for drafting the midway report. The final report remains to
be written.
