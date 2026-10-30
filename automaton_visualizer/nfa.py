"""Thompson construction and epsilon-NFA simulation, without automata libraries."""

from dataclasses import dataclass

from .regex import to_postfix


@dataclass
class NFA:
    states: frozenset[int]
    alphabet: frozenset[str]
    transitions: dict[tuple[int, str | None], frozenset[int]]
    start: int
    accepts: frozenset[int]

    def epsilon_closure(self, states) -> frozenset[int]:
        """Include every state reachable without consuming input (including seeds)."""
        reached = set(states)
        pending = list(reached)
        while pending:
            state = pending.pop()
            for target in self.transitions.get((state, None), ()):
                if target not in reached:
                    reached.add(target)
                    pending.append(target)
        return frozenset(reached)

    def trace(self, word: str) -> list[frozenset[int]]:
        """Return the initial closure and the closure after each input character."""
        active = self.epsilon_closure({self.start})
        history = [active]
        for symbol in word:
            targets = set()
            for state in active:
                targets.update(self.transitions.get((state, symbol), ()))
            active = self.epsilon_closure(targets)
            history.append(active)
        return history

    def accepts_word(self, word: str) -> bool:
        return bool(self.trace(word)[-1] & self.accepts)


def compile_regex(pattern: str) -> tuple[NFA, list[str]]:
    """Build an NFA from postfix fragments and record each construction action.

    Each stack fragment has one entry and one exit. None labels epsilon edges;
    the literal epsilon character is therefore still available when escaped.
    """
    postfix = to_postfix(pattern)
    transitions: dict[tuple[int, str | None], set[int]] = {}
    alphabet = set()
    fragments = []
    steps = []
    count = 0

    def state() -> int:
        nonlocal count
        result = count
        count += 1
        return result

    def edge(source: int, symbol: str | None, target: int) -> None:
        transitions.setdefault((source, symbol), set()).add(target)

    for kind, value in postfix:
        if kind in {"literal", "epsilon"}:
            start, end = state(), state()
            symbol = value if kind == "literal" else None
            if symbol is not None:
                alphabet.add(symbol)
            edge(start, symbol, end)
            steps.append(f"{kind}: q{start} --{repr(symbol) if symbol is not None else 'eps'}--> q{end}")
        elif kind == "star":
            inner_start, inner_end = fragments.pop()
            start, end = state(), state()
            for source, target in ((start, inner_start), (start, end), (inner_end, inner_start), (inner_end, end)):
                edge(source, None, target)
            steps.append(f"star: entry q{start}, exit q{end}; eps edges to enter, skip, repeat, and leave q{inner_start}..q{inner_end}")
        else:
            right_start, right_end = fragments.pop()
            left_start, left_end = fragments.pop()
            if kind == "concat":
                start, end = left_start, right_end
                edge(left_end, None, right_start)
                steps.append(f"concatenate: q{left_end} --eps--> q{right_start}")
            else:
                start, end = state(), state()
                for source, target in ((start, left_start), (start, right_start), (left_end, end), (right_end, end)):
                    edge(source, None, target)
                steps.append(f"union: q{start} branches by eps to q{left_start}, q{right_start}; q{left_end}, q{right_end} join at q{end}")
        fragments.append((start, end))
    start, end = fragments.pop()
    return NFA(frozenset(range(count)), frozenset(alphabet),
               {key: frozenset(value) for key, value in transitions.items()},
               start, frozenset({end})), steps
