"""One finite object behind "AI is math and math is AI".

Run from the repository root:

    python examples/ai_math.py

The first block treats an agent as a finite function and counts the policies.
The second block runs a finite stack program. The third block learns a Boolean
function by finite search, and the fourth reports the sample complexity of the
finite-class bound. The fifth shows the halving mistake bound, the sixth shows
an adversary reaching it, the seventh counts the samples needed to identify the
table, the eighth views the learner as a finite-state process, the ninth bounds
the proof search by the subformula universe, and the last searches for a
propositional derivation and checks it line by line.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model.ai_math import (
    FiniteAgent,
    Instruction,
    adversary_run,
    agent_count,
    check_derivation,
    closure,
    derive,
    filter_space,
    formula_universe,
    halving_mistake_bound,
    halving_run,
    hypothesis_count,
    identification_samples,
    is_closed,
    learn_hypothesis,
    predict,
    predictions_at,
    program_count,
    prop_implication,
    prop_variable,
    reachable_state_count,
    remaining_hypotheses,
    run_program,
    sample_complexity,
    truth_table,
    unanimous_prediction,
    version_space,
)


def main() -> None:
    """Print the agent, learner, and proof-search views."""
    print("== an agent is a finite function ==")
    states = ("s0", "s1", "s2")
    flip = FiniteAgent(
        states,
        states,
        (("s0", "s1"), ("s1", "s2"), ("s2", "s0")),
    )
    swap = FiniteAgent(
        states,
        states,
        (("s0", "s2"), ("s1", "s0"), ("s2", "s1")),
    )
    print(f"states        {states}")
    print(f"policies      {agent_count(len(states), len(states))}")
    print(f"flip(s0)      {flip.act('s0')}")
    print(f"flip o swap   {flip.compose(swap).act('s0')}")
    print(f"2-symbol programs of length 8: {program_count(2, 8)}")
    print()

    print("== a program runs on a finite stack machine ==")
    program = (
        Instruction("load"),
        Instruction("push", 2),
        Instruction("mul"),
        Instruction("push", 1),
        Instruction("add"),
        Instruction("halt"),
    )
    print(f"program       {program}")
    print(f"run(5)        {run_program(program, 5)}")
    print()

    print("== a learner searches a finite truth-table class ==")
    features = 2
    print(f"features      {features}")
    print(f"hypotheses    {hypothesis_count(features)}")
    samples = (
        ((False, False), False),
        ((True, False), True),
        ((False, True), True),
        ((True, True), False),
    )
    table = learn_hypothesis(features, samples)
    print(f"samples       {samples}")
    print(f"learned       {table}")
    if table is not None:
        outputs = tuple(predict(table, inputs) for inputs, _ in samples)
        print(f"predictions   {outputs}")
    print()

    print("== the version space shows the limit ==")
    partial = (((False, False), True),)
    space = version_space(features, partial)
    unseen = (True, True)
    print(f"one sample    {partial[0]}")
    print(f"consistent    {len(space)} of {hypothesis_count(features)}")
    print(f"on {unseen}: {predictions_at(space, unseen)}")
    print(f"unanimous     {unanimous_prediction(space, unseen)}")
    print()

    print("== the finite-class bound is quantitative ==")
    h = hypothesis_count(features)
    epsilon = 0.1
    delta = 0.05
    samples_needed = sample_complexity(h, epsilon, delta)
    print(f"class size    {h}")
    print(f"error budget  {epsilon}")
    print(f"confidence    {1.0 - delta:.2f}")
    print(f"samples       {samples_needed}")
    print()

    print("== halving bounds its mistakes ==")
    target = truth_table(0b0110, features)
    queries = (
        (False, False),
        (True, False),
        (False, True),
        (True, True),
    )
    run = halving_run(features, target, queries)
    print(f"target        {target}")
    print(f"bound         {halving_mistake_bound(features)}")
    print(f"mistakes      {run.mistakes}")
    print(f"surviving     {len(run.version_space)}")
    print(f"contains      {target in run.version_space}")
    print()

    print("== an adversary reaches the bound ==")
    duel = adversary_run(features, queries)
    print(f"bound         {halving_mistake_bound(features)}")
    print(f"mistakes      {duel.mistakes}")
    print(f"target        {duel.target}")
    print(f"identified    {duel.identified}")
    print()

    print("== samples needed to identify the table ==")
    print(f"inputs        {identification_samples(features)}")
    for revealed in range(identification_samples(features) + 1):
        print(f"after {revealed}: {remaining_hypotheses(features, revealed)} left")
    print()

    print("== the learner is a finite-state process ==")
    print(f"tables        {hypothesis_count(features)}")
    print(f"states        {reachable_state_count(features)}")
    narrowed = filter_space(version_space(features, ()), (False, False), True)
    print(f"one label     {len(narrowed)} tables")
    print()

    print("== a proof is a checked finite list ==")
    a = prop_variable("A")
    b = prop_variable("B")
    c = prop_variable("C")
    ab = prop_implication(a, b)
    bc = prop_implication(b, c)
    basis = (a, ab, bc)
    derivation = derive(basis, c)
    print(f"basis         {basis}")
    if derivation is not None:
        print(f"steps         {derivation.steps}")
        print(f"target        {derivation.target}")
        print(f"checked       {check_derivation(derivation.basis, derivation.steps)}")
    else:
        print("no derivation within the budget")
    print()

    print("== the proof search space is finite ==")
    universe = formula_universe(basis)
    closed = closure(basis)
    complete = all(
        (derive(basis, target, max_steps=len(universe)) is not None) == (target in closed)
        for target in universe
    )
    print(f"subformulas   {len(universe)}")
    print(f"closure       {len(closed)}")
    print(f"closed        {is_closed(closed)}")
    print(f"complete      {complete}")
    print()

    print("== the shared shape ==")
    print("agent    : finite function S -> A, composed as a function")
    print("learner  : finite truth table, found by finite search")
    print("proof    : finite derivation, found by finite search and checked")
    print("The identity of AI and math is an interpretation of this shape.")


if __name__ == "__main__":
    main()
