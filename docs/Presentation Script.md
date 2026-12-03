# CLI Automaton Visualizer — Five-Minute Presentation

## Before recording

- Open a terminal in the project folder and increase the font size until it is easy to read on video.
- Keep this script beside the terminal. Run the commands below individually; the quoted paragraphs are your narration, and the stage directions are not meant to be read aloud.
- Rehearse once. Aim for about five minutes, including command execution and pointing out the output. You do not need to read every state or transition.
- Use whichever recording application you already have. Slides are unnecessary.

## 0:00–0:30 — Introduction

> My project is a command-line automaton visualizer. It takes a regular expression and converts it into a nondeterministic finite automaton, then a deterministic finite automaton, and finally a minimized DFA.
>
> The goal is to make those constructions easier to follow by showing the intermediate states, explaining the conversion steps, and tracing input strings. All of the core algorithms are implemented in Python within the project.

## 0:30–1:20 — Regex to NFA

Run:

```powershell
python -m automaton_visualizer 'a|b' --stage nfa --steps --trace a --trace ab
```

Point to the construction actions and the epsilon transitions, then the two traces.

> I'll start with a small expression: a or b. This language contains either the single character a or the single character b.
>
> The program uses Thompson construction to build an NFA. It creates fragments for the literal characters and joins them with epsilon transitions. An epsilon transition changes the state without consuming an input character.
>
> The tracer keeps track of a set of possible active states. It includes states reachable through epsilon transitions before and after reading each character.
>
> Here, a is accepted. But ab is rejected, because the expression must match the entire input. Accepting the first character is not enough if another character remains.

## 1:20–2:15 — NFA to DFA

Run:

```powershell
python -m automaton_visualizer 'a|b' --stage dfa --steps --trace a --trace ab
```

Point to the state mapping and the empty subset, then the traces.

> Next is subset construction. Each DFA state represents a set of NFA states that could be active at the same time.
>
> For each input symbol, the program follows the matching NFA transitions and then takes the epsilon closure. If that resulting subset is new, it becomes a new DFA state.
>
> The mapping here shows exactly which NFA states belong to each DFA state. The empty subset becomes a rejecting trap state. Once the machine reaches it, every further symbol in the alphabet keeps it there.
>
> Unlike the NFA trace, the DFA trace has only one active state at each step. It still accepts a and rejects ab. The representation changes, but the language stays the same.

## 2:15–3:45 — Minimize and trace a larger example

Run:

```powershell
python -m automaton_visualizer '(a|b)*abb' --stage min --steps --trace aabb --trace aba
```

Point to the 14 → 5 → 4 summary, the partition splits, and the mapping `M0 = {D0, D2}`. Then follow the two traces.

> This expression describes strings over a and b that end in abb. The pipeline starts with 14 NFA states, produces 5 DFA states, and reduces those to 4 minimized DFA states.
>
> Minimization uses Moore-style partition refinement. It first separates accepting states from rejecting states. It then splits groups when their states transition into different groups on the same input symbol. That process repeats until the groups stop changing.
>
> States that remain together have the same future acceptance behavior, so they can be merged. Here, DFA states D0 and D2 become the single minimized state M0.
>
> Now I'll trace aabb. The machine follows one transition per character and finishes in an accepting state. For aba, it finishes in a rejecting state, which matches the fact that the string does not end in abb.
>
> The comparison at the bottom shows that the NFA, DFA, and minimized DFA agree on both inputs. Minimization reduces the number of states while preserving the recognized language.

## 3:45–4:40 — Edge cases and verification

Run:

```powershell
python -m automaton_visualizer 'a*' --stage min --trace= --trace aaa --trace b
python -m unittest discover -s tests -v
```

Point briefly to empty-input acceptance, rejection of `b`, and the test summary.

> This final example is a star, which accepts zero or more copies of a. It accepts both the empty string and aaa. It rejects b because b is outside this machine's alphabet.
>
> All 13 automated tests pass. The pipeline tests include 3,810 acceptance comparisons against Python's regex engine across selected expressions and short input strings.
>
> Those comparisons are bounded evidence, not a general proof. Additional tests explore DFA product states to check exact equivalence before and after minimization on the tested machines. They also check that distinct minimized states can be distinguished by some future input.

## 4:40–5:00 — Conclusion

> The tool makes the full conversion pipeline visible in the terminal, from nondeterministic active-state sets to a smaller deterministic machine.
>
> It supports a deliberately small regex grammar, and subset construction can grow exponentially. The implementation and tests were developed with OpenAI Codex assistance. The main result is a working CLI demonstration that connects the algorithms to concrete transitions and acceptance decisions.

## After recording

- Upload the recording using your usual service and check its sharing permissions.
- Open the recording link in a private browser window to confirm that classmates can access it.
- Post the **link**, rather than the video attachment, in the Project Presentations forum.
- The final written report is a separate deliverable submitted in D2L.
