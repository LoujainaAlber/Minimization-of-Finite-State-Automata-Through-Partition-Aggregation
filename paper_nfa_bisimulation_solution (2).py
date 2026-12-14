"""NFA bisimulation minimization inspired by:
Björklund & Cleophas, 'Minimization of Finite State Automata Through
Partition Aggregation', LATA 2017, LNCS 10168, pp. 223-235.

IMPORTANT: This is a clear fixed-point implementation of the coarsest
bisimulation relation (Definition 1 / Theorem 2 target). It is NOT a
line-by-line implementation of the paper's recursive substitution and DAG
Algorithms 1 and 2, and its runtime is not claimed to match Theorem 3.
It supports NFAs without epsilon transitions.
"""
from dataclasses import dataclass
from itertools import product
from typing import Dict, FrozenSet, Hashable, Iterable, List, Set, Tuple

State = Hashable
Symbol = Hashable
Pair = Tuple[State, State]


@dataclass
class NFA:
    states: Set[State]
    alphabet: Set[Symbol]
    transitions: Dict[Tuple[State, Symbol], Set[State]]
    initial_states: Set[State]
    final_states: Set[State]

    def __post_init__(self):
        self.states = set(self.states)
        self.alphabet = set(self.alphabet)
        self.initial_states = set(self.initial_states)
        self.final_states = set(self.final_states)
        self.transitions = {k: set(v) for k, v in self.transitions.items()}
        if not self.initial_states <= self.states:
            raise ValueError("Initial states must belong to states")
        if not self.final_states <= self.states:
            raise ValueError("Final states must belong to states")
        for (state, symbol), destinations in self.transitions.items():
            if state not in self.states or symbol not in self.alphabet:
                raise ValueError("Transition uses an unknown state or symbol")
            if not destinations <= self.states:
                raise ValueError("Transition destination is not a known state")

    def next_states(self, current: Iterable[State], symbol: Symbol) -> Set[State]:
        result: Set[State] = set()
        for state in current:
            result.update(self.transitions.get((state, symbol), set()))
        return result

    def accepts(self, word: Iterable[Symbol]) -> bool:
        current = set(self.initial_states)
        for symbol in word:
            if symbol not in self.alphabet:
                return False
            current = self.next_states(current, symbol)
        return bool(current & self.final_states)


def pair_satisfies_bisimulation(nfa: NFA, p: State, q: State,
                                 relation: Set[Pair]) -> bool:
    """Check the two-way transition matching condition for (p, q)."""
    if (p in nfa.final_states) != (q in nfa.final_states):
        return False
    for symbol in nfa.alphabet:
        p_targets = nfa.transitions.get((p, symbol), set())
        q_targets = nfa.transitions.get((q, symbol), set())
        # Every transition from p must be matched by one from q.
        for p2 in p_targets:
            if not any((p2, q2) in relation for q2 in q_targets):
                return False
        # And every transition from q must be matched by one from p.
        for q2 in q_targets:
            if not any((p2, q2) in relation for p2 in p_targets):
                return False
    return True


def compute_coarsest_bisimulation(nfa: NFA) -> Set[Pair]:
    """Compute the greatest fixed point by repeatedly removing invalid pairs."""
    relation: Set[Pair] = {
        (p, q) for p in nfa.states for q in nfa.states
        if (p in nfa.final_states) == (q in nfa.final_states)
    }
    while True:
        reduced = {
            (p, q) for (p, q) in relation
            if pair_satisfies_bisimulation(nfa, p, q, relation)
        }
        if reduced == relation:
            return relation
        relation = reduced


def build_equivalence_classes(nfa: NFA, relation: Set[Pair]) -> List[Set[State]]:
    """Convert the bisimulation relation into disjoint equivalence classes."""
    remaining = set(nfa.states)
    classes: List[Set[State]] = []
    while remaining:
        state = next(iter(remaining))
        block = {other for other in nfa.states if (state, other) in relation}
        if not block:
            block = {state}
        classes.append(block)
        remaining -= block
    return classes


def construct_quotient_nfa(nfa: NFA, classes: List[Set[State]]) -> NFA:
    """Build the quotient NFA by replacing each class with a frozenset state."""
    class_of = {state: frozenset(block) for block in classes for state in block}
    quotient_states = set(class_of.values())
    quotient_initial = {class_of[s] for s in nfa.initial_states}
    quotient_final = {class_of[s] for s in nfa.final_states}
    quotient_transitions: Dict[Tuple[FrozenSet[State], Symbol], Set[FrozenSet[State]]] = {}

    for block in classes:
        source = class_of[next(iter(block))]
        for symbol in nfa.alphabet:
            destinations: Set[FrozenSet[State]] = set()
            for state in block:
                for target in nfa.transitions.get((state, symbol), set()):
                    destinations.add(class_of[target])
            if destinations:
                quotient_transitions[(source, symbol)] = destinations

    return NFA(quotient_states, set(nfa.alphabet), quotient_transitions,
               quotient_initial, quotient_final)


def minimize_nfa(nfa: NFA):
    relation = compute_coarsest_bisimulation(nfa)
    classes = build_equivalence_classes(nfa, relation)
    minimized = construct_quotient_nfa(nfa, classes)
    return minimized, classes, relation


def validate_language_on_bounded_inputs(original: NFA, minimized: NFA,
                                        max_length: int = 6) -> bool:
    """Compare acceptance for every word up to max_length (testing, not proof)."""
    symbols = sorted(original.alphabet, key=str)
    for length in range(max_length + 1):
        for letters in product(symbols, repeat=length):
            if original.accepts(letters) != minimized.accepts(letters):
                print("Mismatch on word:", ''.join(map(str, letters)))
                return False
    return True


def example():
    # q0 and q1 behave alike; q2 and q3 are both final dead-end states.
    nfa = NFA(
        states={"q0", "q1", "q2", "q3"},
        alphabet={"a"},
        transitions={
            ("q0", "a"): {"q2"},
            ("q1", "a"): {"q3"},
        },
        initial_states={"q0"},
        final_states={"q2", "q3"},
    )
    minimized, classes, relation = minimize_nfa(nfa)
    print("Original number of states:", len(nfa.states))
    print("Minimized number of states:", len(minimized.states))
    print("Equivalence classes:")
    for index, block in enumerate(classes, start=1):
        print(f"  B{index} = {sorted(block, key=str)}")
    print("Language check (all words of length <= 6):",
          validate_language_on_bounded_inputs(nfa, minimized, 6))


if __name__ == "__main__":
    example()
