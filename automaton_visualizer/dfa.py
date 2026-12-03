"""Reachable subset construction and explicit partition-refinement minimization.

Refinement uses full transition signatures (Moore-style), not Hopcroft's
worklist algorithm; no O(n log n) complexity claim is made.
"""

from collections import deque
from dataclasses import dataclass

from .nfa import NFA


@dataclass
class DFA:
    states: frozenset[int]
    alphabet: frozenset[str]
    transitions: dict[tuple[int, str], int]
    start: int
    accepts: frozenset[int]

    def trace(self, word: str) -> list[int | None]:
        active = self.start
        history = [active]
        for symbol in word:
            active = self.transitions.get((active, symbol))
            history.append(active)
        return history

    def accepts_word(self, word: str) -> bool:
        return self.trace(word)[-1] in self.accepts


def determinize(nfa: NFA) -> tuple[DFA, dict[int, frozenset[int]], list[str]]:
    """Compute reachable epsilon-closed subsets, including the empty trap if needed."""
    initial = nfa.epsilon_closure({nfa.start})
    ids = {initial: 0}
    subsets = {0: initial}
    pending = deque([initial])
    transitions = {}
    steps = [f"D0 = epsilon-closure(start) = {sorted(initial)}"]
    while pending:
        subset = pending.popleft()
        source = ids[subset]
        for symbol in sorted(nfa.alphabet):
            moved = set()
            for state in subset:
                moved.update(nfa.transitions.get((state, symbol), ()))
            target = nfa.epsilon_closure(moved)
            new = target not in ids
            if new:
                ids[target] = len(ids)
                subsets[ids[target]] = target
                pending.append(target)
            transitions[source, symbol] = ids[target]
            steps.append(f"D{source} on {symbol!r}: move {sorted(moved)}, closure {sorted(target)} -> D{ids[target]}" + (" (new)" if new else ""))
    accepts = frozenset(i for i, subset in subsets.items() if subset & nfa.accepts)
    return DFA(frozenset(subsets), nfa.alphabet, transitions, 0, accepts), subsets, steps


def minimize(dfa: DFA) -> tuple[DFA, dict[int, frozenset[int]], list[str]]:
    """Minimize a total DFA, discarding unreachable states before refinement.

    Each partition separates accepting from rejecting states. A split groups
    states by destination blocks for every symbol. At the fixed point, states
    in each block have identical future acceptance behavior.
    """
    if dfa.start not in dfa.states or not dfa.accepts <= dfa.states:
        raise ValueError("Invalid DFA start or accepting states")
    for state in dfa.states:
        for symbol in dfa.alphabet:
            if dfa.transitions.get((state, symbol)) not in dfa.states:
                raise ValueError("Minimization requires a total DFA over its alphabet")
    reachable = {dfa.start}
    pending = [dfa.start]
    while pending:
        state = pending.pop()
        for symbol in sorted(dfa.alphabet):
            target = dfa.transitions[state, symbol]
            if target not in reachable:
                reachable.add(target)
                pending.append(target)
    blocks = [frozenset(group) for group in (reachable - dfa.accepts, reachable & dfa.accepts) if group]
    steps = [f"Remove unreachable states: {sorted(dfa.states - reachable)}",
             f"Initial rejecting/accepting blocks: {[sorted(b) for b in blocks]}"]
    alphabet = sorted(dfa.alphabet)
    while True:
        owner = {state: i for i, block in enumerate(blocks) for state in block}
        refined = []
        for block in blocks:
            groups = {}
            for state in sorted(block):
                signature = tuple(owner[dfa.transitions[state, symbol]] for symbol in alphabet)
                groups.setdefault(signature, set()).add(state)
            refined.extend(frozenset(group) for group in groups.values())
            if len(groups) > 1:
                details = "; ".join(f"{sorted(group)} -> blocks {signature}" for signature, group in groups.items())
                steps.append(f"Split {sorted(block)} using symbols {alphabet}: {details}")
        if len(refined) == len(blocks):
            break
        blocks = refined
        steps.append(f"Current blocks: {[sorted(b) for b in blocks]}")
    # Stable labels: start block first, then breadth-first transition order.
    owner = {state: i for i, block in enumerate(blocks) for state in block}
    start_block = owner[dfa.start]
    ids = {start_block: 0}
    queue = deque([start_block])
    transitions = {}
    while queue:
        block_id = queue.popleft()
        representative = min(blocks[block_id])
        for symbol in alphabet:
            target = owner[dfa.transitions[representative, symbol]]
            if target not in ids:
                ids[target] = len(ids)
                queue.append(target)
            transitions[ids[block_id], symbol] = ids[target]
    mapping = {new: blocks[old] for old, new in ids.items()}
    accepts = frozenset(i for i, block in mapping.items() if block & dfa.accepts)
    steps.append("Stable partition: no states in a block can be distinguished by future input.")
    return DFA(frozenset(mapping), dfa.alphabet, transitions, 0, accepts), mapping, steps
