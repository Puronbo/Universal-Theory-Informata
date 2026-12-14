"""One finite object behind "AI is math and math is AI".

Run from the repository root:

    python examples/ai_math.py

The blocks show finite agents, finite programs, finite automata and transducers,
finite learning, halving and identification bounds, checked proof search, finite
truth-table entailment, and game-tree planning.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model.ai_math import (
    FiniteAgent,
    FiniteAutomaton,
    Instruction,
    MealyMachine,
    MooreMachine,
    accepted_words_of_length,
    adversary_run,
    agent_count,
    automaton_count,
    check_derivation,
    closure,
    closure_depth,
    closure_iterates,
    complement_automaton,
    derivative_automaton,
    derive,
    distinguishing_word,
    distinguishing_word_between,
    entails,
    equivalent_automata,
    filter_space,
    formula_universe,
    full_binary_tree,
    game_leaf,
    game_leaf_count,
    game_node_count,
    growth_function,
    halving_mistake_bound,
    halving_run,
    hypothesis_count,
    identification_samples,
    is_closed,
    is_minimal,
    is_tautology,
    leaf_payoffs,
    learn_hypothesis,
    max_node,
    max_strategy_count,
    mealy_count,
    mealy_table_count,
    min_node,
    minimax,
    minimize_automaton,
    moore_count,
    moore_table_count,
    nerode_state_count,
    optimal_move,
    predict,
    predictions_at,
    program_count,
    prop_implication,
    prop_variable,
    reachable_state_count,
    remaining_hypotheses,
    run_program,
    sample_complexity,
    sauer_shelah_bound,
    shatters,
    strategy_value,
    syntactic_monoid_size,
    transition_monoid_size,
    truth_table,
    unanimous_prediction,
    union_automata,
    vc_dimension,
    vc_dimension_full,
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

    print("== an automaton is a finite transition function ==")
    even = FiniteAutomaton(
        ("even", "odd"),
        ("a",),
        (("even", "a", "odd"), ("odd", "a", "even")),
        "even",
        ("even",),
    )
    print(f"automata      {automaton_count(2, 1)}")
    print(f"accepts aaaa  {even.accepts(('a', 'a', 'a', 'a'))}")
    print(f"distinguish   {distinguishing_word(even, 'even', 'odd')}")
    print(f"nerode        {nerode_state_count(even)}")
    print(f"minimal       {is_minimal(even)}")
    print(f"accepted len5 {accepted_words_of_length(even, 5)}")
    print(f"derivative aa {derivative_automaton(even, ('a', 'a')).accepts(())}")
    redundant = FiniteAutomaton(
        ("e0", "e1", "dead"),
        ("a", "b"),
        (
            ("e0", "a", "e1"),
            ("e0", "b", "e0"),
            ("e1", "a", "e0"),
            ("e1", "b", "e1"),
            ("dead", "a", "dead"),
            ("dead", "b", "dead"),
        ),
        "e0",
        ("e0", "e1"),
    )
    minimal = minimize_automaton(redundant)
    print(f"minimized     {len(redundant.states)} -> {len(minimal.states)} states")
    odd = complement_automaton(even)
    together = union_automata(even, odd)
    print(f"complement    odd accepts a: {odd.accepts(('a',))}")
    print(f"union         {len(together.states)} states")
    print(f"monoid        {transition_monoid_size(even)}")
    print(f"syntactic     {syntactic_monoid_size(even)}")
    print(f"equal         {equivalent_automata(redundant, minimal)}")
    print(f"witness       {distinguishing_word_between(even, odd)}")
    print()

    print("== a transducer emits while it moves ==")
    toggle = MealyMachine(
        ("even", "odd"),
        ("a",),
        ("0", "1"),
        (("even", "a", "odd"), ("odd", "a", "even")),
        (("even", "a", "1"), ("odd", "a", "0")),
        "even",
    )
    print(f"mealy tables  {mealy_table_count(2, 1, 2)}")
    print(f"mealy machines {mealy_count(2, 1, 2)}")
    print(f"run aaa       {toggle.run(('a', 'a', 'a'))}")
    labelled = MooreMachine(
        ("even", "odd"),
        ("a",),
        ("0", "1"),
        (("even", "a", "odd"), ("odd", "a", "even")),
        (("even", "0"), ("odd", "1")),
        "even",
    )
    print(f"moore tables  {moore_table_count(2, 1, 2)}")
    print(f"moore machines {moore_count(2, 1, 2)}")
    print(f"moore run aaa {labelled.run(('a', 'a', 'a'))}")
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

    print("== capacity is finite: shattering and VC dimension ==")
    full = tuple(truth_table(index, features) for index in range(hypothesis_count(features)))
    pair = ((False, False), (True, True))
    print(f"growth pair   {growth_function(full, features, pair)} of 4 labelings")
    print(f"shatters pair {shatters(full, features, pair)}")
    print(f"vc full       {vc_dimension(full, features)}")
    print(f"vc formula    {vc_dimension_full(features)}")
    print(f"bound m=3     {sauer_shelah_bound(3, vc_dimension(full, features))}")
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

    print("== a checked proof is semantically sound ==")
    self_implication = prop_implication(a, a)
    print(f"entails       {entails(basis, c)}")
    print(f"tautology     {is_tautology(self_implication)}")
    print(
        "gap           "
        f"{derive((a,), self_implication) is None and entails((a,), self_implication)}"
    )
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
    print(f"depth         {closure_depth(basis)}")
    print(f"iterate 0     {len(closure_iterates(basis, 0))}")
    print(f"iterate 1     {len(closure_iterates(basis, 1))}")
    print(f"iterate 2     {len(closure_iterates(basis, 2))}")
    print()

    print("== planning is finite backward induction ==")
    tree = max_node((game_leaf(10), min_node((game_leaf(0), game_leaf(100)))))
    print(f"largest leaf  {max(leaf_payoffs(tree))}")
    print(f"value         {minimax(tree)}")
    print(f"first move    {optimal_move(tree)}")
    print(f"max strategies {max_strategy_count(tree)}")
    print(f"brute force   {strategy_value(tree)}")
    print()

    print("== a full tree is counted exactly ==")
    for depth in (0, 1, 2, 3):
        full = full_binary_tree(depth, 1)
        print(f"depth {depth}  nodes {game_node_count(full)}  " f"leaves {game_leaf_count(full)}")
    print()

    print("== the shared shape ==")
    print("agent    : finite function S -> A, composed as a function")
    print("machine  : finite transition table, folded over a word")
    print("learner  : finite truth table, found by finite search")
    print("capacity : finite shattered set, counted by restrictions")
    print("proof    : finite derivation, found by finite search and checked")
    print("planner  : finite game tree, valued by backward induction")
    print("The identity of AI and math is an interpretation of this shape.")


if __name__ == "__main__":
    main()
