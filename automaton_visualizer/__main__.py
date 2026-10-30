"""Run with python -m automaton_visualizer."""

import argparse

from .nfa import compile_regex


def state_set(states) -> str:
    return "{" + ", ".join(f"q{s}" for s in sorted(states)) + "}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Construct and trace a Thompson epsilon-NFA.")
    parser.add_argument("regex", help="Literals, (), |, *, and ε; escape reserved literals with backslash")
    parser.add_argument("--trace", action="append", default=[], metavar="WORD", help="Trace a word (repeatable)")
    parser.add_argument("--steps", action="store_true", help="Explain the construction actions")
    args = parser.parse_args()
    try:
        nfa, steps = compile_regex(args.regex)
    except ValueError as error:
        parser.error(str(error))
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
