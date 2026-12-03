"""Run with python -m automaton_visualizer."""

import argparse

from .nfa import compile_regex
from .dfa import determinize, minimize


def state_set(states) -> str:
    return "{" + ", ".join(f"q{s}" for s in sorted(states)) + "}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Explain regex -> NFA -> DFA -> minimized DFA and trace words.")
    parser.add_argument("regex", help="Literals, (), |, *, and ε; escape reserved literals with backslash")
    parser.add_argument("--trace", action="append", default=[], metavar="WORD", help="Trace a word (repeatable)")
    parser.add_argument("--steps", action="store_true", help="Explain the construction actions")
    parser.add_argument("--stage", choices=["nfa", "dfa", "min", "all"], default="all", help="Which machines to display (default: all)")
    args = parser.parse_args()
    try:
        nfa, steps = compile_regex(args.regex)
    except ValueError as error:
        parser.error(str(error))
    dfa, subsets, dfa_steps = determinize(nfa)
    minimal, blocks, min_steps = minimize(dfa)
    print(f"Pipeline: {len(nfa.states)} NFA states -> {len(dfa.states)} DFA states -> {len(minimal.states)} minimized DFA states")
    if args.stage in {"nfa", "all"}:
        render_nfa(nfa, steps, args)
    for machine, prefix, title, mapping, actions in (
        (dfa, "D", "DFA", subsets, dfa_steps),
        (minimal, "M", "Minimized DFA", blocks, min_steps),
    ):
        if args.stage not in {"all", "dfa" if prefix == "D" else "min"}:
            continue
        print(f"\n{title}: {len(machine.states)} states")
        if args.steps:
            for number, action in enumerate(actions, 1):
                print(f"  {number}. {action}")
        source_prefix = "q" if prefix == "D" else "D"
        print("State mapping:")
        for state, members in sorted(mapping.items()):
            labels = ", ".join(f"{source_prefix}{s}" for s in sorted(members))
            markers = (" start" if state == machine.start else "") + (" accepting" if state in machine.accepts else "")
            print(f"  {prefix}{state} = {{{labels}}}{markers}")
        print("Transitions:")
        for (source, symbol), target in sorted(machine.transitions.items()):
            print(f"  {prefix}{source} --{symbol!r}--> {prefix}{target}")
        for word in args.trace:
            history = machine.trace(word)
            print(f"\n{title} trace {word!r}")
            print(f"  start: {prefix}{history[0]}")
            for index, (symbol, state) in enumerate(zip(word, history[1:]), 1):
                label = f"{prefix}{state}" if state is not None else "DEAD (symbol outside alphabet)"
                print(f"  {index}. read {symbol!r}: {label}")
            print("  ACCEPT" if history[-1] in machine.accepts else "  REJECT")
    if args.trace:
        print("\nAcceptance comparison (NFA / DFA / minimized DFA):")
        for word in args.trace:
            outcomes = [m.accepts_word(word) for m in (nfa, dfa, minimal)]
            print(f"  {word!r}: " + " / ".join("ACCEPT" if value else "REJECT" for value in outcomes))


def render_nfa(nfa, steps, args) -> None:
    if args.steps:
        print("Thompson construction")
        for number, step in enumerate(steps, 1):
            print(f"  {number}. {step}")
        print()
    print(f"NFA: {len(nfa.states)} states; alphabet {sorted(nfa.alphabet)!r}")
    print(f"Start: q{nfa.start}; accepting: {state_set(nfa.accepts)}")
    print("Edges (eps consumes no input; quoted labels consume one character):")
    for source in sorted(nfa.states):
        for symbol in [None, *sorted(nfa.alphabet)]:
            for target in sorted(nfa.transitions.get((source, symbol), ())):
                label = "eps" if symbol is None else repr(symbol)
                print(f"  q{source} --{label}--> q{target}")
    for word in args.trace:
        history = nfa.trace(word)
        print(f"\nTrace {word!r}")
        print(f"  start + epsilon closure: {state_set(history[0])}")
        for index, (symbol, active) in enumerate(zip(word, history[1:]), 1):
            print(f"  {index}. read {symbol!r} + epsilon closure: {state_set(active)}")
        print("  ACCEPT" if history[-1] & nfa.accepts else "  REJECT")


if __name__ == "__main__":
    main()
