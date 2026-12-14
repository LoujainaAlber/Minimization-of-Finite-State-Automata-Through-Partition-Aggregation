**Python Implementation of NFA Minimization Through Bisimulation**

This project presents a Python implementation inspired by the research paper *"Minimization of Finite State Automata Through Partition Aggregation"* by Johanna Björklund and Loek Cleophas (2017).

The project addresses the problem of minimizing Nondeterministic Finite Automata (NFA) by identifying and merging bisimulation-equivalent states while preserving the recognized language.

The implementation uses a Fixed-Point Algorithm to:
- Represent and validate NFAs.
- Identify bisimulation-equivalent state pairs.
- Compute the coarsest bisimulation relation.
- Group equivalent states into equivalence classes.
- Construct the minimized quotient NFA.
- Validate language preservation through input-string testing.

The solution was implemented in Python as an alternative approach to the paper's proposed algorithm, using iterative fixed-point computation instead of its recursive substitution and DAG-based implementation.

**Technologies:** Python, Automata Theory, Bisimulation, NFA Minimization, Algorithm Design.

**Research Reference:** Björklund & Cleophas (2017), Springer, LATA 2017.
