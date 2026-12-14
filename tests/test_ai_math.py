"""Tests for the finite AI/math core."""

from __future__ import annotations

import itertools
import math

import pytest

from model.ai_math import (
    MAX_AUTOMATON_STATES,
    MAX_AUTOMATON_SYMBOLS,
    MAX_ENTAILMENT_VARIABLES,
    MAX_FEATURES,
    MAX_GAME_DEPTH,
    MAX_STRATEGY_PAIRS,
    MAX_TRANSITION_MONOID_SIZE,
    MAX_WORD_LENGTH,
    AdversaryRun,
    Derivation,
    FiniteAgent,
    FiniteAutomaton,
    Game,
    HalvingRun,
    Instruction,
    MealyMachine,
    MooreMachine,
    accepted_words_of_length,
    adversary_run,
    agent_count,
    agreement_probability,
    all_inputs,
    automaton_count,
    check_derivation,
    closure,
    closure_depth,
    closure_iterates,
    complement_automaton,
    consistent_with,
    derivative_automaton,
    derive,
    difference_automata,
    distinguishing_word,
    distinguishing_word_between,
    entails,
    equivalent_automata,
    evaluate,
    filter_space,
    formula_universe,
    formula_variables,
    full_binary_tree,
    game_depth,
    game_leaf,
    game_leaf_count,
    game_node_count,
    generalization_bound,
    growth_function,
    halving_mistake_bound,
    halving_run,
    hypothesis_count,
    identification_samples,
    intersection_automata,
    is_closed,
    is_formula,
    is_game,
    is_minimal,
    is_tautology,
    leaf_payoffs,
    learn_hypothesis,
    majority_prediction,
    max_node,
    max_strategy_count,
    mealy_count,
    mealy_table_count,
    min_node,
    min_strategy_count,
    minimax,
    minimize_automaton,
    modus_ponens,
    modus_ponens_step,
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
    reachable_states,
    remaining_hypotheses,
    restriction,
    run_program,
    sample_complexity,
    sauer_shelah_bound,
    shatters,
    strategy_value,
    subformulas,
    symmetric_difference_automata,
    syntactic_monoid,
    syntactic_monoid_size,
    transition_count,
    transition_monoid,
    transition_monoid_size,
    truth_table,
    unanimous_prediction,
    union_automata,
    union_bound,
    vc_dimension,
    vc_dimension_full,
    version_space,
)

A = prop_variable("A")
B = prop_variable("B")
C = prop_variable("C")
D = prop_variable("D")
AB = prop_implication(A, B)
BC = prop_implication(B, C)
AC = prop_implication(A, C)


def make_agent(
    states: tuple[str, ...],
    actions: tuple[str, ...],
    table: tuple[tuple[str, str], ...],
) -> FiniteAgent:
    return FiniteAgent(states, actions, table)


def test_agent_is_a_total_function() -> None:
    agent = make_agent(("s0", "s1"), ("left", "right"), (("s0", "left"), ("s1", "right")))
    assert agent.act("s0") == "left"
    assert agent.act("s1") == "right"


def test_agent_rejects_unknown_state_on_act() -> None:
    agent = make_agent(("s0",), ("go",), (("s0", "go"),))
    with pytest.raises(ValueError, match="unknown state"):
        agent.act("s1")


@pytest.mark.parametrize(
    "build",
    [
        lambda: FiniteAgent(["s0"], ("go",), (("s0", "go"),)),  # type: ignore[arg-type]
        lambda: FiniteAgent(("s0",), ["go"], (("s0", "go"),)),  # type: ignore[arg-type]
        lambda: FiniteAgent(("s0",), ("go",), [("s0", "go")]),  # type: ignore[arg-type]
        lambda: FiniteAgent((), ("go",), ()),
        lambda: FiniteAgent(("s0",), (), ()),
        lambda: FiniteAgent((1,), ("go",), ((1, "go"),)),  # type: ignore[arg-type]
        lambda: FiniteAgent(("s0",), (1,), (("s0", 1),)),  # type: ignore[arg-type]
        lambda: FiniteAgent(("s0", "s0"), ("go",), (("s0", "go"),)),
        lambda: FiniteAgent(("s0",), ("go", "go"), (("s0", "go"),)),
        lambda: FiniteAgent(("s0",), ("go",), (("s0",),)),  # type: ignore[arg-type]
        lambda: FiniteAgent(("s0",), ("go",), ("s0",)),  # type: ignore[arg-type]
        lambda: FiniteAgent(("s0",), ("go",), ((1, 2),)),  # type: ignore[arg-type]
        lambda: FiniteAgent(("s0",), ("go",), (("s0", "stop"),)),
        lambda: FiniteAgent(("s0", "s1"), ("go",), (("s0", "go"), ("s0", "go"))),
        lambda: FiniteAgent(("s0", "s1"), ("go",), (("s0", "go"),)),
    ],
)
def test_agent_rejects_invalid_definitions(build: object) -> None:
    with pytest.raises(ValueError):
        build()  # type: ignore[operator]


def test_agent_composition_is_associative() -> None:
    states = ("s0", "s1", "s2")
    f = make_agent(states, states, (("s0", "s1"), ("s1", "s2"), ("s2", "s0")))
    g = make_agent(states, states, (("s0", "s2"), ("s1", "s0"), ("s2", "s1")))
    h = make_agent(states, states, (("s0", "s0"), ("s1", "s2"), ("s2", "s1")))

    assert f.compose(g).act("s0") == f.act(g.act("s0"))
    assert (f.compose(g)).compose(h) == f.compose(g.compose(h))


def test_agent_composition_requires_an_endomorphism() -> None:
    left = make_agent(("s0",), ("go",), (("s0", "go"),))
    other = make_agent(("s1",), ("go",), (("s1", "go"),))
    with pytest.raises(ValueError, match="share"):
        left.compose(other)

    non_endo = make_agent(("s0",), ("go",), (("s0", "go"),))
    with pytest.raises(ValueError, match="actions"):
        non_endo.compose(non_endo)


def test_agent_count_counts_policies() -> None:
    assert agent_count(1, 1) == 1
    assert agent_count(3, 2) == 8
    assert agent_count(2, 3) == 9


@pytest.mark.parametrize(
    "call",
    [
        lambda: agent_count(0, 1),
        lambda: agent_count(1, 0),
        lambda: agent_count(True, 1),
        lambda: agent_count(1, 1.0),
    ],
)
def test_agent_count_rejects_invalid_sizes(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def test_program_count_counts_finite_strings() -> None:
    assert program_count(1, 0) == 1
    assert program_count(2, 0) == 1
    assert program_count(2, 8) == 256
    assert program_count(4, 3) == 64


@pytest.mark.parametrize(
    "call",
    [
        lambda: program_count(0, 1),
        lambda: program_count(-1, 1),
        lambda: program_count(True, 1),
        lambda: program_count(1.0, 1),
        lambda: program_count(2, -1),
        lambda: program_count(2, True),
        lambda: program_count(2, 1.0),
    ],
)
def test_program_count_rejects_invalid_sizes(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def test_stack_program_computes_an_affine_function() -> None:
    program = (
        Instruction("load"),
        Instruction("push", 2),
        Instruction("mul"),
        Instruction("push", 1),
        Instruction("add"),
        Instruction("halt"),
    )
    assert run_program(program, 5) == 11
    assert run_program(program, -3) == -5


def test_stack_program_can_load_the_input_twice() -> None:
    program = (
        Instruction("load"),
        Instruction("load"),
        Instruction("mul"),
        Instruction("halt"),
    )
    assert run_program(program, 7) == 49


def test_stack_underflow_returns_none() -> None:
    assert run_program((Instruction("add"), Instruction("halt")), 0) is None
    assert run_program((Instruction("mul"),), 0) is None


def test_missing_halt_returns_none() -> None:
    assert run_program((Instruction("load"),), 5) is None
    assert run_program((), 0) is None


def test_step_budget_returns_none() -> None:
    program = (Instruction("load"), Instruction("halt"))
    assert run_program(program, 5, max_steps=1) is None


def test_halt_with_an_empty_stack_returns_none() -> None:
    assert run_program((Instruction("halt"),), 0) is None


@pytest.mark.parametrize(
    "build",
    [
        lambda: Instruction(1),  # type: ignore[arg-type]
        lambda: Instruction("nop"),
        lambda: Instruction("push"),
        lambda: Instruction("push", True),
        lambda: Instruction("push", 1.0),  # type: ignore[arg-type]
        lambda: Instruction("load", 1),
        lambda: Instruction("halt", 0),
    ],
)
def test_instruction_rejects_invalid_definitions(build: object) -> None:
    with pytest.raises(ValueError):
        build()  # type: ignore[operator]


@pytest.mark.parametrize(
    "call",
    [
        lambda: run_program([Instruction("halt")], 0),  # type: ignore[arg-type]
        lambda: run_program((("halt",),), 0),  # type: ignore[arg-type]
        lambda: run_program((Instruction("halt"),), True),
        lambda: run_program((Instruction("halt"),), 1.0),  # type: ignore[arg-type]
        lambda: run_program((Instruction("halt"),), 0, max_steps=0),
        lambda: run_program((Instruction("halt"),), 0, max_steps=True),
        lambda: run_program((Instruction("halt"),), 0, max_steps=1.0),  # type: ignore[arg-type]
    ],
)
def test_run_program_rejects_invalid_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


# Finite automata ------------------------------------------------------------


def even_length_automaton() -> FiniteAutomaton:
    """Accept words over one symbol whose length is even."""
    return FiniteAutomaton(
        ("even", "odd"),
        ("a",),
        (("even", "a", "odd"), ("odd", "a", "even")),
        "even",
        ("even",),
    )


def test_finite_automaton_runs_and_accepts() -> None:
    automaton = even_length_automaton()
    assert automaton.step("even", "a") == "odd"
    assert automaton.step("odd", "a") == "even"
    assert automaton.run(()) == "even"
    assert automaton.run(("a", "a", "a")) == "odd"
    assert automaton.accepts(()) is True
    assert automaton.accepts(("a",)) is False
    assert automaton.accepts(("a", "a")) is True
    assert automaton.accepts(["a", "a", "a", "a"]) is True


def test_automaton_count_matches_full_enumeration() -> None:
    for n_states in (1, 2):
        for n_symbols in (1, 2):
            states = tuple(f"s{index}" for index in range(n_states))
            symbols = tuple(f"a{index}" for index in range(n_symbols))
            pairs = [(state, symbol) for state in states for symbol in symbols]
            count = 0
            for start in states:
                for moves in itertools.product(states, repeat=len(pairs)):
                    transition = tuple(
                        (source, symbol, target)
                        for (source, symbol), target in zip(pairs, moves, strict=True)
                    )
                    for size in range(n_states + 1):
                        for accepting in itertools.combinations(states, size):
                            FiniteAutomaton(states, symbols, transition, start, accepting)
                            count += 1
            assert count == automaton_count(n_states, n_symbols)
            assert transition_count(n_states, n_symbols) == n_states ** (n_states * n_symbols)


def test_reachable_states_and_minimality() -> None:
    automaton = even_length_automaton()
    assert reachable_states(automaton) == ("even", "odd")
    assert nerode_state_count(automaton) == 2
    assert is_minimal(automaton) is True

    unreachable = FiniteAutomaton(
        ("live", "dead"),
        ("a",),
        (("live", "a", "live"), ("dead", "a", "dead")),
        "live",
        ("dead",),
    )
    assert reachable_states(unreachable) == ("live",)
    assert nerode_state_count(unreachable) == 1
    assert is_minimal(unreachable) is False

    equivalent = FiniteAutomaton(
        ("p0", "p1", "p2"),
        ("a",),
        (("p0", "a", "p1"), ("p1", "a", "p2"), ("p2", "a", "p2")),
        "p0",
        ("p1", "p2"),
    )
    assert reachable_states(equivalent) == ("p0", "p1", "p2")
    assert nerode_state_count(equivalent) == 2
    assert is_minimal(equivalent) is False


def test_distinguishing_words_are_shortest() -> None:
    automaton = even_length_automaton()
    assert distinguishing_word(automaton, "even", "odd") == ()
    assert distinguishing_word(automaton, "even", "even") is None

    late = FiniteAutomaton(
        ("p", "q", "r"),
        ("a",),
        (("p", "a", "q"), ("q", "a", "r"), ("r", "a", "r")),
        "p",
        ("r",),
    )
    assert distinguishing_word(late, "p", "q") == ("a",)
    assert distinguishing_word(late, "q", "r") == ()
    assert distinguishing_word(late, "p", "p") is None

    equivalent = FiniteAutomaton(
        ("x", "y"),
        ("a",),
        (("x", "a", "x"), ("y", "a", "y")),
        "x",
        ("x", "y"),
    )
    assert distinguishing_word(equivalent, "x", "y") is None


def test_accepted_words_of_length_counts_exactly() -> None:
    automaton = even_length_automaton()
    assert [accepted_words_of_length(automaton, n) for n in range(6)] == [
        1,
        0,
        1,
        0,
        1,
        0,
    ]
    all_words = FiniteAutomaton(
        ("s",),
        ("a", "b"),
        (("s", "a", "s"), ("s", "b", "s")),
        "s",
        ("s",),
    )
    assert accepted_words_of_length(all_words, 0) == 1
    assert accepted_words_of_length(all_words, 5) == 32
    empty = FiniteAutomaton(
        ("s",),
        ("a",),
        (("s", "a", "s"),),
        "s",
        (),
    )
    assert accepted_words_of_length(empty, 4) == 0


@pytest.mark.parametrize(
    "call",
    [
        lambda: FiniteAutomaton(["s"], ("a",), (("s", "a", "s"),), "s", ()),  # type: ignore[arg-type]
        lambda: FiniteAutomaton(("s",), ["a"], (("s", "a", "s"),), "s", ()),  # type: ignore[arg-type]
        lambda: FiniteAutomaton(("s",), ("a",), [("s", "a", "s")], "s", ()),  # type: ignore[arg-type]
        lambda: FiniteAutomaton((), ("a",), (), "", ()),
        lambda: FiniteAutomaton(("s",), (), (), "s", ()),
        lambda: FiniteAutomaton((1,), ("a",), ((1, "a", 1),), 1, ()),  # type: ignore[arg-type]
        lambda: FiniteAutomaton(("s",), (1,), (("s", 1, "s"),), "s", ()),  # type: ignore[arg-type]
        lambda: FiniteAutomaton(("s", "s"), ("a",), (("s", "a", "s"),), "s", ()),
        lambda: FiniteAutomaton(("s",), ("a", "a"), (("s", "a", "s"),), "s", ()),
        lambda: FiniteAutomaton(
            tuple(f"s{index}" for index in range(MAX_AUTOMATON_STATES + 1)),
            ("a",),
            (),
            "s0",
            (),
        ),
        lambda: FiniteAutomaton(
            ("s",),
            tuple(f"a{index}" for index in range(MAX_AUTOMATON_SYMBOLS + 1)),
            (),
            "s",
            (),
        ),
        lambda: FiniteAutomaton(("s",), ("a",), (("s", "a"),), "s", ()),  # type: ignore[arg-type]
        lambda: FiniteAutomaton(("s",), ("a",), ((1, "a", "s"),), "s", ()),  # type: ignore[arg-type]
        lambda: FiniteAutomaton(("s",), ("a",), (("s", 1, "s"),), "s", ()),  # type: ignore[arg-type]
        lambda: FiniteAutomaton(("s",), ("a",), (("s", "a", 1),), "s", ()),  # type: ignore[arg-type]
        lambda: FiniteAutomaton(("s",), ("a",), (("t", "a", "s"),), "s", ()),
        lambda: FiniteAutomaton(("s",), ("a",), (("s", "b", "s"),), "s", ()),
        lambda: FiniteAutomaton(("s",), ("a",), (("s", "a", "t"),), "s", ()),
        lambda: FiniteAutomaton(("s",), ("a", "b"), (("s", "a", "s"), ("s", "a", "s")), "s", ()),
        lambda: FiniteAutomaton(("s", "t"), ("a",), (("s", "a", "s"),), "s", ()),
        lambda: FiniteAutomaton(("s",), ("a",), (("s", "a", "s"),), "t", ()),
        lambda: FiniteAutomaton(("s",), ("a",), (("s", "a", "s"),), 1, ()),  # type: ignore[arg-type]
        lambda: FiniteAutomaton(("s",), ("a",), (("s", "a", "s"),), "s", ["s"]),  # type: ignore[arg-type]
        lambda: FiniteAutomaton(("s",), ("a",), (("s", "a", "s"),), "s", (1,)),  # type: ignore[arg-type]
        lambda: FiniteAutomaton(("s",), ("a",), (("s", "a", "s"),), "s", ("s", "s")),
        lambda: FiniteAutomaton(("s",), ("a",), (("s", "a", "s"),), "s", ("t",)),
    ],
)
def test_automaton_validation_rejects_bad_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def test_automaton_methods_reject_bad_inputs() -> None:
    automaton = even_length_automaton()
    with pytest.raises(ValueError):
        automaton.step("missing", "a")
    with pytest.raises(ValueError):
        automaton.step("even", "missing")
    with pytest.raises(ValueError):
        automaton.run("aa")
    with pytest.raises(ValueError):
        automaton.run(5)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        automaton.run(("a", "missing"))


@pytest.mark.parametrize(
    "call",
    [
        lambda: automaton_count(0, 1),
        lambda: automaton_count(MAX_AUTOMATON_STATES + 1, 1),
        lambda: automaton_count(True, 1),
        lambda: automaton_count(1.0, 1),
        lambda: automaton_count(1, 0),
        lambda: automaton_count(1, MAX_AUTOMATON_SYMBOLS + 1),
        lambda: transition_count(0, 1),
        lambda: transition_count(1, 0),
        lambda: reachable_states("bad"),
        lambda: nerode_state_count("bad"),
        lambda: is_minimal("bad"),
        lambda: minimize_automaton("bad"),
        lambda: complement_automaton("bad"),
        lambda: union_automata("bad", even_length_automaton()),
        lambda: intersection_automata(even_length_automaton(), "bad"),
        lambda: difference_automata("bad", "bad"),
        lambda: symmetric_difference_automata("bad", even_length_automaton()),
        lambda: transition_monoid("bad"),
        lambda: transition_monoid_size("bad"),
        lambda: equivalent_automata("bad", even_length_automaton()),
        lambda: distinguishing_word_between("bad", even_length_automaton()),
        lambda: accepted_words_of_length("bad", 0),
        lambda: accepted_words_of_length(even_length_automaton(), -1),
        lambda: accepted_words_of_length(even_length_automaton(), True),
        lambda: accepted_words_of_length(even_length_automaton(), MAX_WORD_LENGTH + 1),
        lambda: distinguishing_word("bad", "even", "odd"),
        lambda: distinguishing_word(even_length_automaton(), "missing", "odd"),
        lambda: distinguishing_word(even_length_automaton(), 1, "odd"),
        lambda: distinguishing_word(even_length_automaton(), "even", "missing"),
        lambda: distinguishing_word(even_length_automaton(), "even", 1),
    ],
)
def test_automaton_functions_reject_bad_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def redundant_accept_all_automaton() -> FiniteAutomaton:
    """Accept every word, with two equivalent states and one unreachable state."""
    return FiniteAutomaton(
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


def test_minimization_merges_equivalent_and_drops_unreachable() -> None:
    automaton = redundant_accept_all_automaton()
    minimal = minimize_automaton(automaton)
    assert len(automaton.states) == 3
    assert len(minimal.states) == 1
    assert len(minimal.states) == nerode_state_count(automaton)
    assert reachable_states(minimal) == minimal.states
    assert is_minimal(minimal)
    assert minimal.accepts(())
    assert minimal.accepts(("a", "b", "a", "b"))


def test_minimization_preserves_the_language() -> None:
    for automaton in (
        redundant_accept_all_automaton(),
        even_length_automaton(),
        FiniteAutomaton(
            ("s0", "s1", "s2"),
            ("a",),
            (("s0", "a", "s1"), ("s1", "a", "s0"), ("s2", "a", "s2")),
            "s0",
            ("s0", "s2"),
        ),
    ):
        minimal = minimize_automaton(automaton)
        for length in range(5):
            for word in itertools.product(automaton.alphabet, repeat=length):
                assert minimal.accepts(word) == automaton.accepts(word)


def test_minimization_reaches_a_fixed_size() -> None:
    automaton = redundant_accept_all_automaton()
    first = minimize_automaton(automaton)
    second = minimize_automaton(first)
    assert len(second.states) == len(first.states)
    assert is_minimal(second)


def test_minimization_of_the_empty_language_is_one_state() -> None:
    empty = FiniteAutomaton(
        ("s",),
        ("a",),
        (("s", "a", "s"),),
        "s",
        (),
    )
    minimal = minimize_automaton(empty)
    assert len(minimal.states) == 1
    assert minimal.accepts(()) is False
    assert minimal.accepts(("a", "a")) is False


def test_transition_monoid_of_toggle_has_two_elements() -> None:
    assert transition_monoid(even_length_automaton()) == frozenset({(0, 1), (1, 0)})
    assert transition_monoid_size(even_length_automaton()) == 2


def test_transition_monoid_is_closed_and_realized() -> None:
    automaton = ends_with_a_automaton()
    monoid = transition_monoid(automaton)
    assert (0, 1) in monoid
    size = len(automaton.states)
    for first in monoid:
        for second in monoid:
            composed = tuple(second[first[index]] for index in range(size))
            assert composed in monoid
    realized = {
        _word_transformation(automaton, word)
        for length in range(4)
        for word in itertools.product(automaton.alphabet, repeat=length)
    }
    assert realized == monoid
    assert transition_monoid_size(automaton) == len(monoid)


def test_transition_monoid_of_single_state_is_trivial() -> None:
    automaton = FiniteAutomaton(
        ("s",),
        ("a",),
        (("s", "a", "s"),),
        "s",
        (),
    )
    assert transition_monoid(automaton) == frozenset({(0,)})


def test_transition_monoid_rejects_oversized_monoid() -> None:
    assert MAX_AUTOMATON_STATES**MAX_AUTOMATON_STATES > MAX_TRANSITION_MONOID_SIZE
    states = tuple(f"s{index}" for index in range(MAX_AUTOMATON_STATES))
    cycle = tuple((index + 1) % MAX_AUTOMATON_STATES for index in range(MAX_AUTOMATON_STATES))
    swap = (1, 0) + tuple(range(2, MAX_AUTOMATON_STATES))
    transition = tuple(
        (states[index], symbol, states[image[index]])
        for symbol, image in (("a", cycle), ("b", swap))
        for index in range(MAX_AUTOMATON_STATES)
    )
    automaton = FiniteAutomaton(states, ("a", "b"), transition, "s0", ())
    with pytest.raises(ValueError):
        transition_monoid(automaton)


def test_syntactic_monoid_of_parity_language_has_two_elements() -> None:
    automaton = even_a_count_automaton()
    assert syntactic_monoid(automaton) == frozenset({(0, 1), (1, 0)})
    assert syntactic_monoid_size(automaton) == 2
    assert syntactic_monoid_size(minimize_automaton(automaton)) == 2


def test_syntactic_monoid_ignores_equivalent_and_redundant_states() -> None:
    padded = FiniteAutomaton(
        ("even", "odd", "even2"),
        ("a", "b"),
        (
            ("even", "a", "odd"),
            ("even", "b", "even2"),
            ("odd", "a", "even"),
            ("odd", "b", "odd"),
            ("even2", "a", "odd"),
            ("even2", "b", "even2"),
        ),
        "even",
        ("even", "even2"),
    )
    assert transition_monoid_size(padded) > syntactic_monoid_size(padded)
    assert syntactic_monoid_size(padded) == 2


def test_syntactic_monoid_of_empty_language_is_trivial() -> None:
    empty = FiniteAutomaton(
        ("s", "t"),
        ("a",),
        (("s", "a", "t"), ("t", "a", "s")),
        "s",
        (),
    )
    assert syntactic_monoid(empty) == frozenset({(0,)})
    assert syntactic_monoid_size(empty) == 1


def test_syntactic_monoid_rejects_bad_inputs() -> None:
    with pytest.raises(ValueError):
        syntactic_monoid("bad")
    with pytest.raises(ValueError):
        syntactic_monoid_size("bad")


def test_syntactic_monoid_rejects_oversized_quotient_monoid() -> None:
    states = tuple(f"s{index}" for index in range(MAX_AUTOMATON_STATES))
    cycle = tuple((index + 1) % MAX_AUTOMATON_STATES for index in range(MAX_AUTOMATON_STATES))
    swap = (1, 0) + tuple(range(2, MAX_AUTOMATON_STATES))
    transition = tuple(
        (states[index], symbol, states[image[index]])
        for symbol, image in (("a", cycle), ("b", swap))
        for index in range(MAX_AUTOMATON_STATES)
    )
    automaton = FiniteAutomaton(states, ("a", "b"), transition, "s0", (states[0],))
    with pytest.raises(ValueError):
        syntactic_monoid_size(automaton)


def _word_transformation(automaton: FiniteAutomaton, word: tuple[str, ...]) -> tuple[int, ...]:
    """Return the state transformation induced by ``word``."""
    positions = {state: index for index, state in enumerate(automaton.states)}
    images: list[int] = []
    for state in automaton.states:
        current = state
        for symbol in word:
            current = automaton.step(current, symbol)
        images.append(positions[current])
    return tuple(images)


def even_a_count_automaton() -> FiniteAutomaton:
    """Accept words over ``a`` and ``b`` with an even number of ``a`` symbols."""
    return FiniteAutomaton(
        ("even", "odd"),
        ("a", "b"),
        (
            ("even", "a", "odd"),
            ("even", "b", "even"),
            ("odd", "a", "even"),
            ("odd", "b", "odd"),
        ),
        "even",
        ("even",),
    )


def ends_with_a_automaton() -> FiniteAutomaton:
    """Accept words over ``a`` and ``b`` whose last symbol is ``a``."""
    return FiniteAutomaton(
        ("start", "seen"),
        ("a", "b"),
        (
            ("start", "a", "seen"),
            ("start", "b", "start"),
            ("seen", "a", "seen"),
            ("seen", "b", "start"),
        ),
        "start",
        ("seen",),
    )


def test_complement_automaton_swaps_acceptance() -> None:
    automaton = even_a_count_automaton()
    complement = complement_automaton(automaton)
    complement_twice = complement_automaton(complement)
    for length in range(5):
        for word in itertools.product(automaton.alphabet, repeat=length):
            assert complement.accepts(word) is (not automaton.accepts(word))
            assert complement_twice.accepts(word) == automaton.accepts(word)


def test_derivative_automaton_accepts_exactly_the_suffixes() -> None:
    automaton = even_a_count_automaton()
    for word in itertools.product(automaton.alphabet, repeat=2):
        derivative = derivative_automaton(automaton, word)
        assert derivative.accepting == automaton.accepting
        assert derivative.transition == automaton.transition
        for length in range(4):
            for suffix in itertools.product(automaton.alphabet, repeat=length):
                assert derivative.accepts(suffix) == automaton.accepts(word + suffix)


def test_derivative_by_the_empty_word_is_the_language() -> None:
    automaton = ends_with_a_automaton()
    derivative = derivative_automaton(automaton, ())
    assert equivalent_automata(derivative, automaton)
    assert distinguishing_word_between(derivative, automaton) is None


def test_derivative_composes_by_concatenation() -> None:
    automaton = even_a_count_automaton()
    twice = derivative_automaton(derivative_automaton(automaton, ("a",)), ("a",))
    combined = derivative_automaton(automaton, ("a", "a"))
    assert equivalent_automata(twice, combined)
    assert is_minimal(derivative_automaton(automaton, ("a",)))


def test_derivative_automaton_rejects_bad_inputs() -> None:
    automaton = even_a_count_automaton()
    with pytest.raises(ValueError):
        derivative_automaton("bad", ())  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        derivative_automaton(automaton, "aa")
    with pytest.raises(ValueError):
        derivative_automaton(automaton, 5)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        derivative_automaton(automaton, ("missing",))


def test_language_operations_match_boolean_combinations() -> None:
    left = even_a_count_automaton()
    right = ends_with_a_automaton()
    union = union_automata(left, right)
    intersection = intersection_automata(left, right)
    difference = difference_automata(left, right)
    symmetric = symmetric_difference_automata(left, right)
    assert reachable_states(union) == union.states
    for length in range(5):
        for word in itertools.product(left.alphabet, repeat=length):
            first = left.accepts(word)
            second = right.accepts(word)
            assert union.accepts(word) == (first or second)
            assert intersection.accepts(word) == (first and second)
            assert difference.accepts(word) == (first and not second)
            assert symmetric.accepts(word) == (first != second)


def test_language_operations_compose_with_minimization() -> None:
    combined = intersection_automata(even_a_count_automaton(), ends_with_a_automaton())
    minimal = minimize_automaton(combined)
    assert len(minimal.states) == nerode_state_count(combined)
    assert is_minimal(minimal)
    for length in range(5):
        for word in itertools.product(combined.alphabet, repeat=length):
            assert minimal.accepts(word) == combined.accepts(word)


def test_product_operations_reject_mismatched_alphabets() -> None:
    one_symbol = FiniteAutomaton(
        ("s",),
        ("a",),
        (("s", "a", "s"),),
        "s",
        (),
    )
    for operation in (
        union_automata,
        intersection_automata,
        difference_automata,
        symmetric_difference_automata,
    ):
        with pytest.raises(ValueError):
            operation(even_a_count_automaton(), one_symbol)


def test_product_operations_reject_oversized_products() -> None:
    left, right = oversized_product_pair()
    with pytest.raises(ValueError):
        union_automata(left, right)


def oversized_product_pair() -> tuple[FiniteAutomaton, FiniteAutomaton]:
    """Return two 3-state machines whose product has nine reachable pairs."""
    left = FiniteAutomaton(
        ("s0", "s1", "s2"),
        ("a", "b"),
        (
            ("s0", "a", "s1"),
            ("s1", "a", "s2"),
            ("s2", "a", "s0"),
            ("s0", "b", "s0"),
            ("s1", "b", "s1"),
            ("s2", "b", "s2"),
        ),
        "s0",
        (),
    )
    right = FiniteAutomaton(
        ("t0", "t1", "t2"),
        ("a", "b"),
        (
            ("t0", "a", "t0"),
            ("t1", "a", "t1"),
            ("t2", "a", "t2"),
            ("t0", "b", "t1"),
            ("t1", "b", "t2"),
            ("t2", "b", "t0"),
        ),
        "t0",
        (),
    )
    return left, right


def test_equivalence_rejects_oversized_products() -> None:
    left, right = oversized_product_pair()
    for operation in (equivalent_automata, distinguishing_word_between):
        with pytest.raises(ValueError):
            operation(left, right)


def test_equivalent_automata_agrees_with_exhaustive_word_search() -> None:
    pairs = (
        (even_a_count_automaton(), ends_with_a_automaton()),
        (ends_with_a_automaton(), even_a_count_automaton()),
        (even_a_count_automaton(), minimize_automaton(even_a_count_automaton())),
        (even_a_count_automaton(), even_a_count_automaton()),
    )
    for left, right in pairs:
        brute = all(
            left.accepts(word) == right.accepts(word)
            for length in range(6)
            for word in itertools.product(left.alphabet, repeat=length)
        )
        assert equivalent_automata(left, right) == brute


def test_equivalent_automata_sees_through_redundant_states() -> None:
    empty_single = FiniteAutomaton(
        ("s",),
        ("a",),
        (("s", "a", "s"),),
        "s",
        (),
    )
    empty_two = FiniteAutomaton(
        ("s", "t"),
        ("a",),
        (("s", "a", "t"), ("t", "a", "s")),
        "s",
        (),
    )
    assert equivalent_automata(empty_single, empty_two)
    assert distinguishing_word_between(empty_single, empty_two) is None


def test_distinguishing_word_between_is_shortest_and_sound() -> None:
    left = even_a_count_automaton()
    right = ends_with_a_automaton()
    word = distinguishing_word_between(left, right)
    assert word is not None
    assert left.accepts(word) != right.accepts(word)
    for length in range(len(word)):
        for shorter in itertools.product(left.alphabet, repeat=length):
            assert left.accepts(shorter) == right.accepts(shorter)
    assert distinguishing_word_between(right, left) is not None
    assert distinguishing_word_between(left, left) is None


def test_distinguishing_word_between_reconstructs_a_nonempty_witness() -> None:
    even = FiniteAutomaton(
        ("e", "o"),
        ("a",),
        (("e", "a", "o"), ("o", "a", "e")),
        "e",
        ("e",),
    )
    mod_four = FiniteAutomaton(
        ("q0", "q1", "q2", "q3"),
        ("a",),
        (
            ("q0", "a", "q1"),
            ("q1", "a", "q2"),
            ("q2", "a", "q3"),
            ("q3", "a", "q0"),
        ),
        "q0",
        ("q0",),
    )
    assert distinguishing_word_between(even, mod_four) == ("a", "a")
    assert distinguishing_word_between(mod_four, even) == ("a", "a")
    assert equivalent_automata(even, mod_four) is False


def test_equivalence_rejects_mismatched_alphabets() -> None:
    one_symbol = FiniteAutomaton(
        ("s",),
        ("a",),
        (("s", "a", "s"),),
        "s",
        (),
    )
    for operation in (equivalent_automata, distinguishing_word_between):
        with pytest.raises(ValueError):
            operation(even_a_count_automaton(), one_symbol)


# Finite transducers ---------------------------------------------------------


def toggle_transducer() -> MealyMachine:
    """Emit ``x`` from ``f0`` and ``y`` from ``f1``, toggling on every input."""
    return MealyMachine(
        ("f0", "f1"),
        ("a",),
        ("x", "y"),
        (("f0", "a", "f1"), ("f1", "a", "f0")),
        (("f0", "a", "x"), ("f1", "a", "y")),
        "f0",
    )


def test_mealy_machine_runs_and_emits() -> None:
    machine = toggle_transducer()
    assert machine.step("f0", "a") == "f1"
    assert machine.emit("f0", "a") == "x"
    assert machine.state_after(()) == "f0"
    assert machine.state_after(("a", "a", "a")) == "f1"
    assert machine.run(()) == ()
    assert machine.run(("a", "a", "a")) == ("x", "y", "x")
    assert machine.run(["a"]) == ("x",)


def test_mealy_composition_is_a_cascade() -> None:
    first = toggle_transducer()
    second = MealyMachine(
        ("g0", "g1"),
        ("x", "y"),
        ("0", "1"),
        (("g0", "x", "g1"), ("g0", "y", "g0"), ("g1", "x", "g0"), ("g1", "y", "g1")),
        (("g0", "x", "1"), ("g0", "y", "0"), ("g1", "x", "1"), ("g1", "y", "0")),
        "g0",
    )
    composed = second.compose(first)
    assert composed.run(("a",)) == ("1",)
    assert composed.run(("a", "a")) == ("1", "0")
    assert composed.run(("a", "a", "a")) == ("1", "0", "1")


def test_mealy_count_matches_full_enumeration() -> None:
    for n_states in (1, 2):
        for n_outputs in (1, 2):
            tables = set()
            for cells in itertools.product(
                itertools.product(range(n_states), range(n_outputs)),
                repeat=n_states,
            ):
                tables.add(cells)
            assert mealy_table_count(n_states, 1, n_outputs) == len(tables)
            assert mealy_count(n_states, 1, n_outputs) == n_states * len(tables)


@pytest.mark.parametrize(
    "call",
    [
        lambda: MealyMachine(["s"], ("a",), ("x",), (("s", "a", "s"),), (("s", "a", "x"),), "s"),  # type: ignore[arg-type]
        lambda: MealyMachine(("s",), ["a"], ("x",), (("s", "a", "s"),), (("s", "a", "x"),), "s"),  # type: ignore[arg-type]
        lambda: MealyMachine(("s",), ("a",), ["x"], (("s", "a", "s"),), (("s", "a", "x"),), "s"),  # type: ignore[arg-type]
        lambda: MealyMachine(("s",), ("a",), ("x",), [("s", "a", "s")], (("s", "a", "x"),), "s"),  # type: ignore[arg-type]
        lambda: MealyMachine(("s",), ("a",), ("x",), (("s", "a", "s"),), [("s", "a", "x")], "s"),  # type: ignore[arg-type]
        lambda: MealyMachine((), ("a",), ("x",), (), (), "s"),
        lambda: MealyMachine(("s",), (), ("x",), (), (), "s"),
        lambda: MealyMachine(("s",), ("a",), (), (), (), "s"),
        lambda: MealyMachine((1,), ("a",), ("x",), (), (), 1),  # type: ignore[arg-type]
        lambda: MealyMachine(("s",), (1,), ("x",), (), (), "s"),  # type: ignore[arg-type]
        lambda: MealyMachine(("s",), ("a",), (1,), (), (), "s"),  # type: ignore[arg-type]
        lambda: MealyMachine(
            ("s", "s"), ("a",), ("x",), (("s", "a", "s"),), (("s", "a", "x"),), "s"
        ),
        lambda: MealyMachine(("s",), ("a", "a"), ("x",), (), (), "s"),
        lambda: MealyMachine(("s",), ("a",), ("x", "x"), (), (), "s"),
        lambda: MealyMachine(
            tuple(f"s{index}" for index in range(MAX_AUTOMATON_STATES + 1)),
            ("a",),
            ("x",),
            (),
            (),
            "s0",
        ),
        lambda: MealyMachine(
            ("s",),
            tuple(f"a{index}" for index in range(MAX_AUTOMATON_SYMBOLS + 1)),
            ("x",),
            (),
            (),
            "s",
        ),
        lambda: MealyMachine(
            ("s",),
            ("a",),
            tuple(f"x{index}" for index in range(MAX_AUTOMATON_SYMBOLS + 1)),
            (),
            (),
            "s",
        ),
        lambda: MealyMachine(
            ("s",), ("a",), ("x",), (("s", "a"),), (("s", "a", "x"),), "s"
        ),  # type: ignore[arg-type]
        lambda: MealyMachine(
            ("s",), ("a",), ("x",), ((1, "a", "s"),), (("s", "a", "x"),), "s"
        ),  # type: ignore[arg-type]
        lambda: MealyMachine(
            ("s",), ("a",), ("x",), (("s", 1, "s"),), (("s", "a", "x"),), "s"
        ),  # type: ignore[arg-type]
        lambda: MealyMachine(
            ("s",), ("a",), ("x",), (("s", "a", 1),), (("s", "a", "x"),), "s"
        ),  # type: ignore[arg-type]
        lambda: MealyMachine(("s",), ("a",), ("x",), (("t", "a", "s"),), (("s", "a", "x"),), "s"),
        lambda: MealyMachine(("s",), ("a",), ("x",), (("s", "b", "s"),), (("s", "a", "x"),), "s"),
        lambda: MealyMachine(("s",), ("a",), ("x",), (("s", "a", "t"),), (("s", "a", "x"),), "s"),
        lambda: MealyMachine(
            ("s",), ("a", "b"), ("x",), (("s", "a", "s"), ("s", "a", "s")), (("s", "a", "x"),), "s"
        ),
        lambda: MealyMachine(
            ("s",), ("a",), ("x",), (("s", "a", "s"),), (("s", "a"),), "s"
        ),  # type: ignore[arg-type]
        lambda: MealyMachine(
            ("s",), ("a",), ("x",), (("s", "a", "s"),), ((1, "a", "x"),), "s"
        ),  # type: ignore[arg-type]
        lambda: MealyMachine(
            ("s",), ("a",), ("x",), (("s", "a", "s"),), (("s", 1, "x"),), "s"
        ),  # type: ignore[arg-type]
        lambda: MealyMachine(
            ("s",), ("a",), ("x",), (("s", "a", "s"),), (("s", "a", 1),), "s"
        ),  # type: ignore[arg-type]
        lambda: MealyMachine(("s",), ("a",), ("x",), (("s", "a", "s"),), (("t", "a", "x"),), "s"),
        lambda: MealyMachine(("s",), ("a",), ("x",), (("s", "a", "s"),), (("s", "b", "x"),), "s"),
        lambda: MealyMachine(("s",), ("a",), ("x",), (("s", "a", "s"),), (("s", "a", "y"),), "s"),
        lambda: MealyMachine(
            ("s", "t"), ("a",), ("x",), (("s", "a", "s"),), (("s", "a", "x"),), "s"
        ),
        lambda: MealyMachine(
            ("s",), ("a", "b"), ("x",), (("s", "a", "s"),), (("s", "a", "x"),), "s"
        ),
        lambda: MealyMachine(("s",), ("a",), ("x",), (("s", "a", "s"),), (("s", "a", "x"),), "t"),
        lambda: MealyMachine(
            ("s",), ("a",), ("x",), (("s", "a", "s"),), (("s", "a", "x"),), 1
        ),  # type: ignore[arg-type]
        lambda: MealyMachine(
            ("s",),
            ("a",),
            ("x",),
            (("s", "a", "s"),),
            (("s", "a", "x"), ("s", "a", "x")),
            "s",
        ),
        lambda: MealyMachine(("s",), ("a",), ("x",), (("s", "a", "s"),), (), "s"),
    ],
)
def test_mealy_validation_rejects_bad_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def test_mealy_methods_reject_bad_inputs() -> None:
    machine = toggle_transducer()
    with pytest.raises(ValueError):
        machine.step("missing", "a")
    with pytest.raises(ValueError):
        machine.step("f0", "missing")
    with pytest.raises(ValueError):
        machine.emit("missing", "a")
    with pytest.raises(ValueError):
        machine.emit("f0", "missing")
    with pytest.raises(ValueError):
        machine.run("aa")
    with pytest.raises(ValueError):
        machine.run(5)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        machine.run(("a", "missing"))
    with pytest.raises(ValueError):
        machine.state_after("aa")
    with pytest.raises(ValueError):
        machine.state_after(5)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        machine.state_after(("missing",))


def test_mealy_composition_rejects_bad_inputs() -> None:
    machine = toggle_transducer()
    with pytest.raises(ValueError):
        machine.compose("bad")  # type: ignore[arg-type]

    wrong_outputs = MealyMachine(
        ("f0",),
        ("a",),
        ("z",),
        (("f0", "a", "f0"),),
        (("f0", "a", "z"),),
        "f0",
    )
    with pytest.raises(ValueError):
        machine.compose(wrong_outputs)

    wide = MealyMachine(
        ("s0", "s1", "s2"),
        ("x",),
        ("y",),
        tuple((f"s{i}", "x", f"s{(i + 1) % 3}") for i in range(3)),
        tuple((f"s{i}", "x", "y") for i in range(3)),
        "s0",
    )
    tokens = MealyMachine(
        ("s0", "s1", "s2"),
        ("a",),
        ("x",),
        tuple((f"s{i}", "a", f"s{(i + 1) % 3}") for i in range(3)),
        tuple((f"s{i}", "a", "x") for i in range(3)),
        "s0",
    )
    with pytest.raises(ValueError):
        wide.compose(tokens)


@pytest.mark.parametrize(
    "call",
    [
        lambda: mealy_table_count(0, 1, 1),
        lambda: mealy_table_count(MAX_AUTOMATON_STATES + 1, 1, 1),
        lambda: mealy_table_count(True, 1, 1),
        lambda: mealy_table_count(1.0, 1, 1),
        lambda: mealy_table_count(1, 0, 1),
        lambda: mealy_table_count(1, MAX_AUTOMATON_SYMBOLS + 1, 1),
        lambda: mealy_table_count(1, 1, 0),
        lambda: mealy_table_count(1, 1, MAX_AUTOMATON_SYMBOLS + 1),
        lambda: mealy_count(0, 1, 1),
        lambda: mealy_count(1, 0, 1),
        lambda: mealy_count(1, 1, 0),
    ],
)
def test_mealy_count_rejects_bad_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def toggle_moore() -> MooreMachine:
    """Output ``x`` from ``f0`` and ``y`` from ``f1``, toggling on every input."""
    return MooreMachine(
        ("f0", "f1"),
        ("a",),
        ("x", "y"),
        (("f0", "a", "f1"), ("f1", "a", "f0")),
        (("f0", "x"), ("f1", "y")),
        "f0",
    )


def test_moore_machine_labels_states_and_runs() -> None:
    machine = toggle_moore()
    assert machine.step("f0", "a") == "f1"
    assert machine.emit("f0") == "x"
    assert machine.state_after(()) == "f0"
    assert machine.state_after(("a", "a", "a")) == "f1"
    assert machine.run(()) == ("x",)
    assert machine.run(("a",)) == ("x", "y")
    assert machine.run(("a", "a", "a")) == ("x", "y", "x", "y")
    assert machine.run(["a"]) == ("x", "y")


def test_moore_composition_is_a_cascade() -> None:
    first = toggle_moore()
    second = MooreMachine(
        ("g0", "g1"),
        ("x", "y"),
        ("0", "1"),
        (("g0", "x", "g1"), ("g0", "y", "g0"), ("g1", "x", "g0"), ("g1", "y", "g1")),
        (("g0", "0"), ("g1", "1")),
        "g0",
    )
    composed = second.compose(first)
    assert composed.run(()) == ("0",)
    assert composed.run(("a",)) == ("0", "1")
    assert composed.run(("a", "a")) == ("0", "1", "1")
    assert composed.run(("a", "a", "a")) == ("0", "1", "1", "0")
    assert composed.run(("a", "a", "a", "a")) == ("0", "1", "1", "0", "0")


def test_moore_count_matches_full_enumeration() -> None:
    for n_states in (1, 2):
        for n_outputs in (1, 2):
            transitions = set(itertools.product(range(n_states), repeat=n_states))
            outputs = set(itertools.product(range(n_outputs), repeat=n_states))
            assert moore_table_count(n_states, 1, n_outputs) == len(transitions) * len(outputs)
            assert moore_count(n_states, 1, n_outputs) == (
                n_states * len(transitions) * len(outputs)
            )


def test_moore_methods_reject_bad_inputs() -> None:
    machine = toggle_moore()
    with pytest.raises(ValueError):
        machine.step("missing", "a")
    with pytest.raises(ValueError):
        machine.step("f0", "missing")
    with pytest.raises(ValueError):
        machine.emit("missing")
    with pytest.raises(ValueError):
        machine.run("aa")
    with pytest.raises(ValueError):
        machine.run(5)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        machine.run(("a", "missing"))
    with pytest.raises(ValueError):
        machine.state_after("aa")
    with pytest.raises(ValueError):
        machine.state_after(5)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        machine.state_after(("missing",))


def test_moore_composition_rejects_bad_inputs() -> None:
    machine = toggle_moore()
    with pytest.raises(ValueError):
        machine.compose("bad")  # type: ignore[arg-type]

    wrong_outputs = MooreMachine(
        ("f0",),
        ("a",),
        ("z",),
        (("f0", "a", "f0"),),
        (("f0", "z"),),
        "f0",
    )
    with pytest.raises(ValueError):
        machine.compose(wrong_outputs)

    wide = MooreMachine(
        ("s0", "s1", "s2"),
        ("x",),
        ("y",),
        tuple((f"s{i}", "x", f"s{(i + 1) % 3}") for i in range(3)),
        tuple((f"s{i}", "y") for i in range(3)),
        "s0",
    )
    tokens = MooreMachine(
        ("s0", "s1", "s2"),
        ("a",),
        ("x",),
        tuple((f"s{i}", "a", f"s{(i + 1) % 3}") for i in range(3)),
        tuple((f"s{i}", "x") for i in range(3)),
        "s0",
    )
    with pytest.raises(ValueError):
        wide.compose(tokens)


@pytest.mark.parametrize(
    "call",
    [
        lambda: moore_table_count(0, 1, 1),
        lambda: moore_table_count(MAX_AUTOMATON_STATES + 1, 1, 1),
        lambda: moore_table_count(True, 1, 1),
        lambda: moore_table_count(1.0, 1, 1),
        lambda: moore_table_count(1, 0, 1),
        lambda: moore_table_count(1, MAX_AUTOMATON_SYMBOLS + 1, 1),
        lambda: moore_table_count(1, 1, 0),
        lambda: moore_table_count(1, 1, MAX_AUTOMATON_SYMBOLS + 1),
        lambda: moore_count(0, 1, 1),
        lambda: moore_count(1, 0, 1),
        lambda: moore_count(1, 1, 0),
    ],
)
def test_moore_count_rejects_bad_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


@pytest.mark.parametrize(
    "call",
    [
        lambda: MooreMachine(["s"], ("a",), ("x",), (("s", "a", "s"),), (("s", "x"),), "s"),  # type: ignore[arg-type]
        lambda: MooreMachine(("s",), ["a"], ("x",), (("s", "a", "s"),), (("s", "x"),), "s"),  # type: ignore[arg-type]
        lambda: MooreMachine(("s",), ("a",), ["x"], (("s", "a", "s"),), (("s", "x"),), "s"),  # type: ignore[arg-type]
        lambda: MooreMachine(("s",), ("a",), ("x",), [("s", "a", "s")], (("s", "x"),), "s"),  # type: ignore[arg-type]
        lambda: MooreMachine(("s",), ("a",), ("x",), (("s", "a", "s"),), [("s", "x")], "s"),  # type: ignore[arg-type]
        lambda: MooreMachine((), ("a",), ("x",), (), (), "s"),
        lambda: MooreMachine(("s",), (), ("x",), (), (), "s"),
        lambda: MooreMachine(("s",), ("a",), (), (), (), "s"),
        lambda: MooreMachine((1,), ("a",), ("x",), (), (), 1),  # type: ignore[arg-type]
        lambda: MooreMachine(("s",), (1,), ("x",), (), (), "s"),  # type: ignore[arg-type]
        lambda: MooreMachine(("s",), ("a",), (1,), (), (), "s"),  # type: ignore[arg-type]
        lambda: MooreMachine(("s", "s"), ("a",), ("x",), (("s", "a", "s"),), (("s", "x"),), "s"),
        lambda: MooreMachine(("s",), ("a", "a"), ("x",), (), (), "s"),
        lambda: MooreMachine(("s",), ("a",), ("x", "x"), (), (), "s"),
        lambda: MooreMachine(
            tuple(f"s{index}" for index in range(MAX_AUTOMATON_STATES + 1)),
            ("a",),
            ("x",),
            (),
            (),
            "s0",
        ),
        lambda: MooreMachine(
            ("s",),
            tuple(f"a{index}" for index in range(MAX_AUTOMATON_SYMBOLS + 1)),
            ("x",),
            (),
            (),
            "s",
        ),
        lambda: MooreMachine(
            ("s",),
            ("a",),
            tuple(f"x{index}" for index in range(MAX_AUTOMATON_SYMBOLS + 1)),
            (),
            (),
            "s",
        ),
        lambda: MooreMachine(
            ("s",), ("a",), ("x",), (("s", "a"),), (("s", "x"),), "s"
        ),  # type: ignore[arg-type]
        lambda: MooreMachine(
            ("s",), ("a",), ("x",), ((1, "a", "s"),), (("s", "x"),), "s"
        ),  # type: ignore[arg-type]
        lambda: MooreMachine(
            ("s",), ("a",), ("x",), (("s", 1, "s"),), (("s", "x"),), "s"
        ),  # type: ignore[arg-type]
        lambda: MooreMachine(
            ("s",), ("a",), ("x",), (("s", "a", 1),), (("s", "x"),), "s"
        ),  # type: ignore[arg-type]
        lambda: MooreMachine(("s",), ("a",), ("x",), (("t", "a", "s"),), (("s", "x"),), "s"),
        lambda: MooreMachine(("s",), ("a",), ("x",), (("s", "b", "s"),), (("s", "x"),), "s"),
        lambda: MooreMachine(("s",), ("a",), ("x",), (("s", "a", "t"),), (("s", "x"),), "s"),
        lambda: MooreMachine(
            ("s",), ("a", "b"), ("x",), (("s", "a", "s"), ("s", "a", "s")), (("s", "x"),), "s"
        ),
        lambda: MooreMachine(
            ("s",), ("a",), ("x",), (("s", "a", "s"),), (("s",),), "s"
        ),  # type: ignore[arg-type]
        lambda: MooreMachine(
            ("s",), ("a",), ("x",), (("s", "a", "s"),), ((1, "x"),), "s"
        ),  # type: ignore[arg-type]
        lambda: MooreMachine(
            ("s",), ("a",), ("x",), (("s", "a", "s"),), (("s", 1),), "s"
        ),  # type: ignore[arg-type]
        lambda: MooreMachine(("s",), ("a",), ("x",), (("s", "a", "s"),), (("t", "x"),), "s"),
        lambda: MooreMachine(("s",), ("a",), ("x",), (("s", "a", "s"),), (("s", "y"),), "s"),
        lambda: MooreMachine(("s", "t"), ("a",), ("x",), (("s", "a", "s"),), (("s", "x"),), "s"),
        lambda: MooreMachine(("s",), ("a", "b"), ("x",), (("s", "a", "s"),), (("s", "x"),), "s"),
        lambda: MooreMachine(("s",), ("a",), ("x",), (("s", "a", "s"),), (("s", "x"),), "t"),
        lambda: MooreMachine(
            ("s",), ("a",), ("x",), (("s", "a", "s"),), (("s", "x"),), 1
        ),  # type: ignore[arg-type]
        lambda: MooreMachine(
            ("s",), ("a",), ("x",), (("s", "a", "s"),), (("s", "x"), ("s", "x")), "s"
        ),
        lambda: MooreMachine(("s",), ("a",), ("x",), (("s", "a", "s"),), (), "s"),
    ],
)
def test_moore_validation_rejects_bad_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def test_hypothesis_count_and_truth_tables() -> None:
    assert hypothesis_count(1) == 4
    assert hypothesis_count(2) == 16
    assert hypothesis_count(MAX_FEATURES) == 2 ** (2**MAX_FEATURES)

    table = truth_table(0b0110, 2)
    assert table == (False, True, True, False)
    assert predict(table, (False, False)) is False
    assert predict(table, (True, False)) is True
    assert predict(table, (False, True)) is True
    assert predict(table, (True, True)) is False


@pytest.mark.parametrize("n", [0, -1, True, 1.0, MAX_FEATURES + 1])
def test_hypothesis_count_rejects_invalid_features(n: object) -> None:
    with pytest.raises(ValueError):
        hypothesis_count(n)  # type: ignore[arg-type]


@pytest.mark.parametrize("index", [-1, 1 << 4, True, 1.0])
def test_truth_table_rejects_invalid_indices(index: object) -> None:
    with pytest.raises(ValueError):
        truth_table(index, 2)  # type: ignore[arg-type]


def test_predict_rejects_bad_inputs() -> None:
    with pytest.raises(ValueError, match="empty"):
        predict((False,), ())
    with pytest.raises(ValueError, match="length"):
        predict((False,), (True, False))
    with pytest.raises(ValueError, match="booleans"):
        predict((False, True, False, True), (0, False))  # type: ignore[arg-type]


def test_consistent_with_handles_agreement_disagreement_and_empty() -> None:
    table = truth_table(0b0110, 2)
    agreeing = (((False, False), False), ((True, False), True))
    disagreeing = (((False, False), True),)
    assert consistent_with(table, agreeing) is True
    assert consistent_with(table, disagreeing) is False
    assert consistent_with(table, ()) is True


def test_learn_hypothesis_finds_xor() -> None:
    xor_samples = (
        ((False, False), False),
        ((True, False), True),
        ((False, True), True),
        ((True, True), False),
    )
    table = learn_hypothesis(2, xor_samples)
    assert table is not None
    assert all(predict(table, inputs) is label for inputs, label in xor_samples)


def test_learn_hypothesis_returns_none_for_contradictory_labels() -> None:
    contradictory = (
        ((False, False), True),
        ((False, False), False),
    )
    assert learn_hypothesis(2, contradictory) is None


@pytest.mark.parametrize(
    "call",
    [
        lambda: learn_hypothesis(0, ()),
        lambda: learn_hypothesis(MAX_FEATURES + 1, ()),
        lambda: learn_hypothesis(1, (5,)),  # type: ignore[arg-type]
        lambda: learn_hypothesis(1, ((False, True, False),)),  # type: ignore[arg-type]
        lambda: learn_hypothesis(1, ((5, True),)),  # type: ignore[arg-type]
        lambda: learn_hypothesis(1, (((0,), True),)),  # type: ignore[arg-type]
        lambda: learn_hypothesis(2, (((False,), True),)),  # type: ignore[arg-type]
        lambda: learn_hypothesis(1, (((False,), 1),)),  # type: ignore[arg-type]
    ],
)
def test_learn_hypothesis_rejects_invalid_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def test_version_space_starts_full_and_narrows() -> None:
    assert len(version_space(2, ())) == hypothesis_count(2)

    one_sample = (((False, False), True),)
    space = version_space(2, one_sample)
    assert len(space) == hypothesis_count(2) // 2
    assert all(predict(table, (False, False)) is True for table in space)


def test_version_space_finds_the_xor_table() -> None:
    xor_samples = (
        ((False, False), False),
        ((True, False), True),
        ((False, True), True),
        ((True, True), False),
    )
    space = version_space(2, xor_samples)
    assert space == (truth_table(0b0110, 2),)


def test_predictions_at_exposes_disagreement() -> None:
    full = version_space(2, ())
    assert predictions_at(full, (False, False)) == (False, True)
    assert unanimous_prediction(full, (False, False)) is None

    partial = version_space(2, (((False, False), True),))
    assert predictions_at(partial, (True, True)) == (False, True)


def test_unanimous_prediction_returns_the_shared_value() -> None:
    table = truth_table(0b0110, 2)
    assert predictions_at((table,), (True, False)) == (True,)
    assert unanimous_prediction((table,), (True, False)) is True


def test_empty_version_space_has_no_prediction() -> None:
    assert predictions_at((), (False,)) == ()
    assert unanimous_prediction((), (False,)) is None


def test_predictions_at_rejects_bad_inputs() -> None:
    with pytest.raises(ValueError, match="empty"):
        predictions_at((), ())
    with pytest.raises(ValueError, match="length"):
        predictions_at(((False,),), (True, False))
    with pytest.raises(ValueError, match="booleans"):
        predictions_at(((False, True),), (0,))  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "call",
    [
        lambda: version_space(0, ()),
        lambda: version_space(MAX_FEATURES + 1, ()),
        lambda: version_space(1, (5,)),  # type: ignore[arg-type]
        lambda: version_space(1, (((False, True), True),)),  # type: ignore[arg-type]
    ],
)
def test_version_space_rejects_invalid_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def test_agreement_probability() -> None:
    assert agreement_probability(0.5, 4) == pytest.approx(0.0625)
    assert agreement_probability(0.0, 10) == 1.0
    assert agreement_probability(1.0, 3) == 0.0
    assert agreement_probability(0.5, 0) == 1.0


@pytest.mark.parametrize(
    "call",
    [
        lambda: agreement_probability(-0.1, 1),
        lambda: agreement_probability(1.1, 1),
        lambda: agreement_probability(True, 1),
        lambda: agreement_probability("x", 1),
        lambda: agreement_probability(float("nan"), 1),
        lambda: agreement_probability(float("inf"), 1),
        lambda: agreement_probability(0.5, -1),
        lambda: agreement_probability(0.5, True),
    ],
)
def test_agreement_probability_rejects_invalid_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def test_union_bound() -> None:
    assert union_bound(1, 0.5, 4) == pytest.approx(0.0625)
    assert union_bound(32, 0.5, 4) == 1.0
    assert union_bound(1, 0.0, 3) == 1.0
    assert union_bound(1, 1.0, 0) == 1.0


@pytest.mark.parametrize(
    "call",
    [
        lambda: union_bound(0, 0.5, 1),
        lambda: union_bound(True, 0.5, 1),
        lambda: union_bound(16, -0.1, 1),
        lambda: union_bound(16, 1.1, 1),
        lambda: union_bound(16, 0.5, -1),
        lambda: union_bound(16, 0.5, True),
    ],
)
def test_union_bound_rejects_invalid_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def test_generalization_bound_matches_the_closed_form() -> None:
    expected = (math.log(16) + math.log(20)) / 100
    assert generalization_bound(16, 100, 0.05) == pytest.approx(expected)
    assert generalization_bound(1, 100, 0.5) == pytest.approx(math.log(2) / 100)
    assert generalization_bound(16, 1, 0.05) == 1.0


def test_generalization_bound_is_monotone() -> None:
    assert generalization_bound(16, 1000, 0.05) < generalization_bound(16, 100, 0.05)
    assert generalization_bound(100, 100, 0.05) > generalization_bound(16, 100, 0.05)
    assert generalization_bound(16, 100, 0.01) > generalization_bound(16, 100, 0.1)


@pytest.mark.parametrize(
    "call",
    [
        lambda: generalization_bound(0, 1, 0.5),
        lambda: generalization_bound(16, 0, 0.5),
        lambda: generalization_bound(16, True, 0.5),
        lambda: generalization_bound(16, 1, 0.0),
        lambda: generalization_bound(16, 1, 1.0),
        lambda: generalization_bound(16, 1, -0.1),
        lambda: generalization_bound(16, 1, 1.1),
        lambda: generalization_bound(16, 1, True),
    ],
)
def test_generalization_bound_rejects_invalid_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def test_sample_complexity_rounds_up() -> None:
    assert sample_complexity(16, 0.1, 0.05) == 58
    assert sample_complexity(1, 0.5, 0.5) == 2
    samples = sample_complexity(16, 0.1, 0.05)
    assert generalization_bound(16, samples, 0.05) <= 0.1


@pytest.mark.parametrize(
    "call",
    [
        lambda: sample_complexity(0, 0.1, 0.05),
        lambda: sample_complexity(16, 0.0, 0.05),
        lambda: sample_complexity(16, 1.0, 0.05),
        lambda: sample_complexity(16, -0.1, 0.05),
        lambda: sample_complexity(16, 1.1, 0.05),
        lambda: sample_complexity(16, 0.1, 0.0),
        lambda: sample_complexity(16, 0.1, 1.0),
        lambda: sample_complexity(16, 0.1, True),
    ],
)
def test_sample_complexity_rejects_invalid_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def test_majority_prediction() -> None:
    tables = version_space(1, ())
    assert majority_prediction(tables, (False,)) is None
    assert majority_prediction((), (False,)) is None
    assert majority_prediction((truth_table(0b0100, 2),), (False, False)) is False
    assert majority_prediction((truth_table(0b1111, 2),), (False, False)) is True


def test_majority_prediction_rejects_bad_inputs() -> None:
    with pytest.raises(ValueError, match="empty"):
        majority_prediction((), ())
    with pytest.raises(ValueError, match="length"):
        majority_prediction(((False,),), (True, False))


def test_halving_mistake_bound_is_two_to_the_n() -> None:
    assert halving_mistake_bound(1) == 2
    assert halving_mistake_bound(2) == 4
    assert halving_mistake_bound(3) == 8
    assert halving_mistake_bound(MAX_FEATURES) == 1 << MAX_FEATURES


@pytest.mark.parametrize("n", [0, MAX_FEATURES + 1, True, 1.0])
def test_halving_mistake_bound_rejects_invalid_features(n: object) -> None:
    with pytest.raises(ValueError):
        halving_mistake_bound(n)  # type: ignore[arg-type]


def test_halving_identifies_every_two_feature_target() -> None:
    inputs = [
        (False, False),
        (True, False),
        (False, True),
        (True, True),
    ]
    bound = halving_mistake_bound(2)
    for index in range(hypothesis_count(2)):
        target = truth_table(index, 2)
        run = halving_run(2, target, inputs)
        assert run.mistakes <= bound
        assert target in run.version_space
        assert len(run.version_space) * (1 << run.mistakes) <= hypothesis_count(2)


def test_halving_identifies_every_three_feature_target() -> None:
    inputs = [tuple(bool((row >> position) & 1) for position in range(3)) for row in range(8)]
    bound = halving_mistake_bound(3)
    for index in range(hypothesis_count(3)):
        target = truth_table(index, 3)
        run = halving_run(3, target, inputs)
        assert run.mistakes <= bound
        assert target in run.version_space
        assert len(run.version_space) * (1 << run.mistakes) <= hypothesis_count(3)


def test_halving_can_reduce_to_one_hypothesis() -> None:
    target = (True, True)
    run = halving_run(1, target, ((False,), (True,)))
    assert isinstance(run, HalvingRun)
    assert run.mistakes == 2
    assert run.identified
    assert run.version_space == (target,)


def test_halving_is_not_identified_before_enough_queries() -> None:
    target = truth_table(0b0110, 2)
    run = halving_run(2, target, ())
    assert run.predictions == ()
    assert run.mistakes == 0
    assert not run.identified
    assert len(run.version_space) == hypothesis_count(2)


def test_halving_rejects_invalid_inputs() -> None:
    with pytest.raises(ValueError, match="sequence"):
        halving_run(1, 5, ())  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="entries"):
        halving_run(1, (True,), ())
    with pytest.raises(ValueError, match="booleans"):
        halving_run(1, (True, 0), ())  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="sequence"):
        halving_run(1, (True, False), (5,))  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="inputs"):
        halving_run(1, (True, False), ((True, False),))
    with pytest.raises(ValueError, match="booleans"):
        halving_run(1, (True, False), ((0,),))  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        halving_run(0, (True,), ())


def test_halving_run_is_frozen() -> None:
    run = halving_run(1, (False, True), ())
    with pytest.raises(AttributeError):
        run.mistakes = 1  # type: ignore[misc]


def test_adversary_forces_the_full_bound() -> None:
    for n in (1, 2, 3):
        inputs = [
            tuple(bool((row >> position) & 1) for position in range(n)) for row in range(1 << n)
        ]
        run = adversary_run(n, inputs)
        assert isinstance(run, AdversaryRun)
        assert run.mistakes == halving_mistake_bound(n)
        assert run.identified
        assert run.version_space == (run.target,)


def test_adversary_answers_are_consistent() -> None:
    inputs = ((False,), (True,))
    run = adversary_run(1, inputs)
    assert run.target == (True, True)
    assert all(predict(run.target, query) for query in inputs)


def test_adversary_does_not_recount_repeated_queries() -> None:
    run = adversary_run(1, ((False,), (False,)))
    assert run.mistakes == 1
    assert not run.identified
    assert len(run.version_space) == 2


def test_adversary_rejects_invalid_inputs() -> None:
    with pytest.raises(ValueError):
        adversary_run(0, ())
    with pytest.raises(ValueError, match="sequence"):
        adversary_run(1, (5,))  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="inputs"):
        adversary_run(1, ((True, False),))
    with pytest.raises(ValueError, match="booleans"):
        adversary_run(1, ((0,),))  # type: ignore[arg-type]


def test_identification_samples_is_the_input_count() -> None:
    assert identification_samples(1) == 2
    assert identification_samples(2) == 4
    assert identification_samples(3) == 8
    assert identification_samples(MAX_FEATURES) == 1 << MAX_FEATURES


@pytest.mark.parametrize("n", [0, MAX_FEATURES + 1, True, 1.0])
def test_identification_samples_rejects_invalid_features(n: object) -> None:
    with pytest.raises(ValueError):
        identification_samples(n)  # type: ignore[arg-type]


def test_remaining_hypotheses_endpoints() -> None:
    assert remaining_hypotheses(2, 0) == hypothesis_count(2)
    assert remaining_hypotheses(2, 4) == 1
    assert remaining_hypotheses(3, 8) == 1


@pytest.mark.parametrize("n", [1, 2, 3])
def test_remaining_hypotheses_matches_the_version_space(n: int) -> None:
    inputs = [tuple(bool((row >> position) & 1) for position in range(n)) for row in range(1 << n)]
    for index in range(hypothesis_count(n)):
        target = truth_table(index, n)
        for revealed in range(len(inputs) + 1):
            samples = tuple(
                (inputs[position], predict(target, inputs[position]))
                for position in range(revealed)
            )
            assert len(version_space(n, samples)) == remaining_hypotheses(n, revealed)


@pytest.mark.parametrize(
    "call",
    [
        lambda: remaining_hypotheses(0, 0),
        lambda: remaining_hypotheses(MAX_FEATURES + 1, 0),
        lambda: remaining_hypotheses(2, 5),
        lambda: remaining_hypotheses(2, -1),
        lambda: remaining_hypotheses(2, True),
        lambda: remaining_hypotheses(2, 1.0),
    ],
)
def test_remaining_hypotheses_rejects_invalid_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def test_filter_space_narrows_by_one_label() -> None:
    space = version_space(2, ())
    narrowed = filter_space(space, (False, False), True)
    assert len(narrowed) == remaining_hypotheses(2, 1)
    assert all(predict(table, (False, False)) for table in narrowed)
    assert filter_space((), (False, False), True) == ()


def test_filter_space_matches_sequential_narrowing() -> None:
    space = version_space(2, ())
    inputs = [(False, False), (True, False)]
    for inputs_at, label in zip(inputs, (True, False), strict=False):
        space = filter_space(space, inputs_at, label)
    expected = version_space(2, ((inputs[0], True), (inputs[1], False)))
    assert space == expected


def test_filter_space_rejects_invalid_inputs() -> None:
    with pytest.raises(ValueError, match="empty"):
        filter_space((), (), True)
    with pytest.raises(ValueError, match="sequence"):
        filter_space((), 5, True)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="booleans"):
        filter_space((), (0,), True)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="label"):
        filter_space((), (True,), 1)  # type: ignore[arg-type]


def test_reachable_state_count() -> None:
    assert reachable_state_count(1) == 9
    assert reachable_state_count(2) == 81
    assert reachable_state_count(3) == 3**8
    assert reachable_state_count(2) == 3 ** identification_samples(2)


@pytest.mark.parametrize("n", [0, MAX_FEATURES + 1, True, 1.0])
def test_reachable_state_count_rejects_invalid_features(n: object) -> None:
    with pytest.raises(ValueError):
        reachable_state_count(n)  # type: ignore[arg-type]


@pytest.mark.parametrize("n", [1, 2])
def test_reachable_state_count_matches_enumeration(n: int) -> None:
    inputs = [tuple(bool((row >> position) & 1) for position in range(n)) for row in range(1 << n)]
    spaces = set()
    for labeling in itertools.product((None, False, True), repeat=len(inputs)):
        samples = tuple(
            (inputs[position], label)
            for position, label in enumerate(labeling)
            if label is not None
        )
        spaces.add(version_space(n, samples))
    assert len(spaces) == reachable_state_count(n)


def test_formula_constructors() -> None:
    assert A == ("var", "A")
    assert AB == ("impl", A, B)
    assert is_formula(A)
    assert is_formula(AB)
    assert not is_formula(("var",))
    assert not is_formula(("var", ""))
    assert not is_formula(("var", 1))
    assert not is_formula(("impl", A))
    assert not is_formula(("impl", ("bad",), B))
    assert not is_formula(("other", A, B))
    assert not is_formula(())
    assert not is_formula("A")


@pytest.mark.parametrize("name", ["", 1, None])
def test_prop_variable_rejects_bad_names(name: object) -> None:
    with pytest.raises(ValueError):
        prop_variable(name)  # type: ignore[arg-type]


def test_prop_implication_rejects_non_formulas() -> None:
    with pytest.raises(ValueError, match="left"):
        prop_implication(("bad",), B)
    with pytest.raises(ValueError, match="right"):
        prop_implication(A, ("bad",))


def test_modus_ponens_both_directions_and_failure() -> None:
    assert modus_ponens(A, AB, B) is True
    assert modus_ponens(AB, A, B) is True
    assert modus_ponens(A, BC, C) is False
    assert modus_ponens(("x", A, B), A, B) is False
    assert modus_ponens(A, ("x", A, B), B) is False


def test_check_derivation_accepts_a_valid_proof() -> None:
    basis = (A, AB, BC)
    steps = (A, AB, B, BC, C)
    assert check_derivation(basis, steps) is True


def test_check_derivation_rejects_an_unjustified_step() -> None:
    assert check_derivation((A, AB, BC), (C,)) is False
    assert check_derivation((), ()) is True


def test_check_derivation_rejects_non_formulas() -> None:
    with pytest.raises(ValueError, match="basis"):
        check_derivation((("bad",),), ())
    with pytest.raises(ValueError, match="step"):
        check_derivation((A,), (("bad",),))


def test_derivation_validates_construction() -> None:
    derivation = Derivation((A, AB, BC), (A, AB, B, BC, C), C)
    assert derivation.target == C

    with pytest.raises(ValueError, match="tuples"):
        Derivation([A], (A,), A)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="tuples"):
        Derivation((A,), [A], A)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="valid derivation"):
        Derivation((A,), (B,), B)
    with pytest.raises(ValueError, match="target"):
        Derivation((A,), (A,), B)


def test_derive_finds_a_proof() -> None:
    derivation = derive((A, AB, BC), C, max_steps=5)
    assert derivation is not None
    assert derivation.target == C
    assert check_derivation(derivation.basis, derivation.steps) is True


def test_derive_returns_a_premise_directly() -> None:
    derivation = derive((A, B), B)
    assert derivation is not None
    assert derivation.steps == (A, B)


def test_derive_returns_none_when_the_target_is_out_of_reach() -> None:
    assert derive((A, AB, BC), C, max_steps=2) is None
    assert derive((A,), B, max_steps=4) is None
    assert derive((A, AB, BC, AC), D, max_steps=16) is None


@pytest.mark.parametrize(
    "call",
    [
        lambda: derive((), A),
        lambda: derive((("bad",),), A),
        lambda: derive((A,), ("bad",)),  # type: ignore[arg-type]
        lambda: derive((A,), B, max_steps=0),
        lambda: derive((A,), B, max_steps=True),
        lambda: derive((A,), B, max_steps=1.0),  # type: ignore[arg-type]
    ],
)
def test_derive_rejects_invalid_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def test_subformulas_includes_nested_parts() -> None:
    assert subformulas(A) == frozenset({A})
    assert subformulas(AB) == frozenset({AB, A, B})
    cd = prop_implication(C, D)
    nested = prop_implication(AB, cd)
    assert subformulas(nested) == frozenset({nested, AB, A, B, cd, C, D})
    assert subformulas(prop_implication(AB, AB)) == frozenset({AB, A, B, prop_implication(AB, AB)})


def test_formula_universe_is_the_union_of_subformulas() -> None:
    assert formula_universe((A, AB)) == frozenset({A, AB, B})
    assert formula_universe(()) == frozenset()


def test_closure_adds_modus_ponens_conclusions() -> None:
    assert closure((A, AB, BC)) == frozenset({A, AB, BC, B, C})
    assert closure((A, AB)) == frozenset({A, AB, B})
    assert closure((AB,)) == frozenset({AB})


def test_closure_is_idempotent_and_closed() -> None:
    closed = closure((A, AB, BC))
    assert is_closed(closed)
    assert not is_closed((A, AB, BC))
    assert closure(closed) == closed
    assert closure((A, AB, BC, B)) == closed


def test_closure_stays_inside_the_subformula_universe() -> None:
    basis = (A, AB, BC)
    assert closure(basis) <= formula_universe(basis)


def test_modus_ponens_step_adds_exactly_one_round() -> None:
    assert modus_ponens_step((A, AB, BC)) == frozenset({A, AB, BC, B})
    assert modus_ponens_step((A, AB, BC, B)) == frozenset({A, AB, BC, B, C})
    assert modus_ponens_step((A,)) == frozenset({A})
    assert modus_ponens_step(()) == frozenset()


def test_closure_iterates_reaches_the_fixed_point() -> None:
    basis = (A, AB, BC)
    closed = closure(basis)
    assert closure_iterates(basis, 0) == frozenset(basis)
    assert closure_iterates(basis, 1) == frozenset({A, AB, BC, B})
    assert closure_iterates(basis, 2) == closed
    assert closure_iterates(basis, 100) == closed
    assert closure_iterates((), 3) == frozenset()
    for depth in range(5):
        assert closure_iterates(basis, depth) <= closure_iterates(basis, depth + 1)


def test_closure_depth_is_the_first_fixed_point() -> None:
    assert closure_depth((A, AB, BC)) == 2
    assert closure_depth((A, AB)) == 1
    assert closure_depth((AB,)) == 0
    assert closure_depth((A,)) == 0
    assert closure_depth(()) == 0
    for basis in ((A, AB, BC), (A, AB), (AB,), (A,), ()):
        depth = closure_depth(basis)
        closed = closure(basis)
        assert closure_iterates(basis, depth) == closed
        assert closure_iterates(basis, depth + 1) == closed
        if depth:
            assert closure_iterates(basis, depth - 1) != closed


def test_derive_is_complete_for_the_closure() -> None:
    basis = (A, AB, BC)
    universe = formula_universe(basis)
    closed = closure(basis)
    budget = len(universe)
    for target in universe:
        result = derive(basis, target, max_steps=budget)
        assert (result is not None) == (target in closed)


def test_derive_leaves_underivable_subformulas_alone() -> None:
    basis = (AB,)
    universe = formula_universe(basis)
    assert A in universe
    assert A not in closure(basis)
    assert derive(basis, A, max_steps=len(universe)) is None
    assert derive(basis, AB, max_steps=len(universe)) is not None


@pytest.mark.parametrize(
    "call",
    [
        lambda: subformulas(("bad",)),
        lambda: formula_universe((A, ("bad",))),
        lambda: closure((A, ("bad",))),
        lambda: is_closed((A, ("bad",))),
        lambda: modus_ponens_step(("bad",)),
        lambda: closure_iterates((A, ("bad",)), 0),
        lambda: closure_iterates((A,), -1),
        lambda: closure_iterates((A,), True),
        lambda: closure_depth((A, ("bad",))),
    ],
)
def test_proof_closure_rejects_invalid_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


# Finite concept classes -----------------------------------------------------


def test_all_inputs_enumerates_the_boolean_cube() -> None:
    assert all_inputs(1) == ((False,), (True,))
    assert all_inputs(2) == (
        (False, False),
        (False, True),
        (True, False),
        (True, True),
    )


def test_restriction_follows_the_given_input_order() -> None:
    xor = truth_table(0b0110, 2)
    inputs = ((True, False), (False, False), (True, True))
    assert restriction(xor, 2, inputs) == (True, False, False)
    assert restriction(xor, 2, ()) == ()


def test_growth_function_counts_distinct_restrictions() -> None:
    constants = ((False, False), (True, True))
    assert growth_function(constants, 1, all_inputs(1)) == 2
    assert growth_function((constants[0],), 1, all_inputs(1)) == 1
    assert growth_function(constants, 1, ()) == 1
    full = tuple(truth_table(index, 2) for index in range(16))
    pair = ((False, False), (True, True))
    assert growth_function(full, 2, pair) == 4


def test_shatters_requires_every_labeling() -> None:
    constants = ((False, False), (True, True))
    assert shatters(constants, 1, ((False,),)) is True
    assert shatters(constants, 1, all_inputs(1)) is False
    assert shatters(constants, 1, ()) is True
    full = tuple(truth_table(index, 2) for index in range(16))
    assert shatters(full, 2, all_inputs(2)) is True


def test_vc_dimension_examples() -> None:
    assert vc_dimension(((False, False),), 1) == 0
    assert vc_dimension(((False, False), (True, True)), 1) == 1
    assert vc_dimension(((False,) * 4, (True,) * 4), 2) == 1
    xor = truth_table(0b0110, 2)
    not_xor = truth_table(0b1001, 2)
    assert vc_dimension((xor, not_xor), 2) == 1
    full = tuple(truth_table(index, 2) for index in range(16))
    assert vc_dimension(full, 2) == 4
    full3 = tuple(truth_table(index, 3) for index in range(256))
    assert vc_dimension(full3, 3) == 8


def test_full_class_has_vc_dimension_two_to_the_n() -> None:
    for n in range(1, MAX_FEATURES + 1):
        assert vc_dimension_full(n) == 2**n


def test_sauer_shelah_bound_values() -> None:
    assert sauer_shelah_bound(0, 0) == 1
    assert sauer_shelah_bound(5, 0) == 1
    assert sauer_shelah_bound(5, 1) == 6
    assert sauer_shelah_bound(5, 5) == 32
    assert sauer_shelah_bound(5, 10) == 32
    assert sauer_shelah_bound(3, 8) == 8


def test_sauer_shelah_holds_on_finite_classes() -> None:
    full3 = tuple(truth_table(index, 3) for index in range(256))
    dimension = vc_dimension(full3, 3)
    inputs = all_inputs(3)
    for size in range(5):
        for subset in itertools.combinations(inputs, size):
            growth = growth_function(full3, 3, subset)
            assert growth <= sauer_shelah_bound(size, dimension)
    constants = ((False,) * 8, (True,) * 8)
    constant_dimension = vc_dimension(constants, 3)
    for size in range(4):
        for subset in itertools.combinations(inputs, size):
            growth = growth_function(constants, 3, subset)
            assert growth <= sauer_shelah_bound(size, constant_dimension)


def test_shattering_is_downward_closed() -> None:
    full2 = tuple(truth_table(index, 2) for index in range(16))
    inputs = all_inputs(2)
    for size in range(len(inputs) + 1):
        for subset in itertools.combinations(inputs, size):
            if not shatters(full2, 2, subset):
                continue
            for smaller in range(len(subset) + 1):
                for sub_subset in itertools.combinations(subset, smaller):
                    assert shatters(full2, 2, sub_subset) is True


def test_shattering_implies_a_large_enough_class() -> None:
    full2 = tuple(truth_table(index, 2) for index in range(16))
    for subset in ((), ((False, False),), ((False, False), (True, True)), all_inputs(2)):
        assert shatters(full2, 2, subset) is True
        assert len(full2) >= 2 ** len(subset)
    constants = ((False,) * 4, (True,) * 4)
    assert shatters(constants, 2, ((False, False),)) is True
    assert len(constants) >= 2
    assert shatters(constants, 2, all_inputs(2)) is False


@pytest.mark.parametrize(
    "call",
    [
        lambda: all_inputs(0),
        lambda: all_inputs(MAX_FEATURES + 1),
        lambda: all_inputs(True),
        lambda: restriction((False,), 2, all_inputs(2)),
        lambda: restriction((False, True), 1, (("bad",),)),
        lambda: restriction((False, True), 0, ()),
        lambda: growth_function((), 1, all_inputs(1)),
        lambda: growth_function("bad", 1, all_inputs(1)),
        lambda: growth_function(([False, True],), 1, all_inputs(1)),
        lambda: growth_function(((False,),), 1, all_inputs(1)),
        lambda: growth_function(((False, 1),), 1, all_inputs(1)),
        lambda: growth_function(((False, True),), 1, "bad"),
        lambda: growth_function(((False, True),), 1, (5,)),
        lambda: growth_function(((False, True),), 1, ((False, False),)),
        lambda: growth_function(((False, True),), 1, ((False, 1),)),
        lambda: growth_function(((False, True),), 1, ((False,), (False,))),
        lambda: shatters((), 1, all_inputs(1)),
        lambda: vc_dimension((), 1),
        lambda: vc_dimension(((False,),), 1),
        lambda: vc_dimension_full(0),
        lambda: sauer_shelah_bound(-1, 0),
        lambda: sauer_shelah_bound(0, -1),
        lambda: sauer_shelah_bound(True, 0),
    ],
)
def test_concept_class_functions_reject_bad_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


# Finite proof semantics -----------------------------------------------------


def test_formula_variables_are_sorted_and_distinct() -> None:
    assert formula_variables(A) == ("A",)
    assert formula_variables(AB) == ("A", "B")
    assert formula_variables(prop_implication(D, prop_implication(C, D))) == ("C", "D")


def test_evaluate_is_the_truth_table() -> None:
    assert evaluate(A, {"A": True}) is True
    assert evaluate(AB, {"A": False, "B": False}) is True
    assert evaluate(AB, {"A": True, "B": False}) is False
    nested = prop_implication(A, prop_implication(B, A))
    assert evaluate(nested, {"A": True, "B": False}) is True
    assert evaluate(AB, {"A": True, "B": True, "extra": False}) is True


@pytest.mark.parametrize(
    "call",
    [
        lambda: evaluate(A, {}),
        lambda: evaluate(A, {"A": 1}),
        lambda: evaluate(("bad",), {"A": True}),
        lambda: evaluate(A, [("A", True)]),
    ],
)
def test_evaluate_rejects_bad_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def test_entails_is_finite_truth_table_entailment() -> None:
    assert entails((A, AB), B) is True
    assert entails((A, AB, BC), C) is True
    assert entails((A, B), AB) is True
    assert entails((A,), A) is True
    assert entails((), prop_implication(A, A)) is True
    assert entails((), prop_implication(A, prop_implication(B, A))) is True
    assert entails((), A) is False
    assert entails((AB,), B) is False
    assert entails((A, prop_implication(B, A)), B) is False


def test_tautologies_and_non_tautologies() -> None:
    assert is_tautology(prop_implication(A, A)) is True
    assert is_tautology(prop_implication(A, prop_implication(B, A))) is True
    assert is_tautology(A) is False
    assert is_tautology(AB) is False


def test_checked_derivations_are_semantically_sound() -> None:
    bases = ((A,), (A, AB), (A, AB, BC), (AB, BC), (A, B, AB))
    for basis in bases:
        universe = formula_universe(basis)
        for target in universe:
            result = derive(basis, target, max_steps=len(universe))
            if result is not None:
                assert entails(basis, target) is True


def test_semantic_entailment_can_outrun_proof_search() -> None:
    self_implication = prop_implication(A, A)
    assert entails((A,), self_implication) is True
    assert derive((A,), self_implication, max_steps=8) is None


def test_entailment_has_a_documented_variable_limit() -> None:
    formula = prop_variable("v0")
    for index in range(1, MAX_ENTAILMENT_VARIABLES + 1):
        formula = prop_implication(formula, prop_variable(f"v{index}"))
    assert len(formula_variables(formula)) == MAX_ENTAILMENT_VARIABLES + 1
    with pytest.raises(ValueError, match="at most"):
        entails((), formula)


@pytest.mark.parametrize(
    "call",
    [
        lambda: entails((("bad",),), A),
        lambda: entails((A,), ("bad",)),
        lambda: is_tautology(("bad",)),
    ],
)
def test_entailment_rejects_bad_inputs(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


# Finite game planning -------------------------------------------------------


def sample_game() -> Game:
    """Max chooses a certain 3 or a Min subtree whose best value is 2."""
    return max_node((game_leaf(3), min_node((game_leaf(5), game_leaf(2)))))


def trap_game() -> Game:
    """The largest leaf is 100, but Max's value is only 10."""
    return max_node((game_leaf(10), min_node((game_leaf(0), game_leaf(100)))))


def nested_game() -> Game:
    """A three-ply tree with both players moving at two levels."""
    return max_node(
        (
            min_node((game_leaf(1), game_leaf(8))),
            min_node((max_node((game_leaf(6), game_leaf(2))),)),
        )
    )


def test_game_leaf_is_an_integer_terminal() -> None:
    assert game_leaf(7) == 7
    assert minimax(game_leaf(7)) == 7
    assert optimal_move(game_leaf(7)) is None
    assert leaf_payoffs(game_leaf(7)) == (7,)
    assert game_depth(game_leaf(7)) == 0
    assert game_node_count(game_leaf(7)) == 1
    assert game_leaf_count(game_leaf(7)) == 1
    assert max_strategy_count(game_leaf(7)) == 1
    assert min_strategy_count(game_leaf(7)) == 1
    assert strategy_value(game_leaf(7)) == 7


def test_minimax_alternates_max_and_min() -> None:
    assert minimax(sample_game()) == 3
    assert minimax(trap_game()) == 10
    assert minimax(nested_game()) == 6


def test_minimax_handles_negative_payoffs() -> None:
    assert minimax(max_node((-5, -2))) == -2
    assert minimax(min_node((-5, -2))) == -5


def test_optimal_move_returns_the_first_best_child() -> None:
    assert optimal_move(sample_game()) == 0
    assert optimal_move(trap_game()) == 0
    assert optimal_move(nested_game()) == 1
    assert optimal_move(max_node((2, 2, 1))) == 0
    assert optimal_move(min_node((3, 1, 2))) == 1
    assert optimal_move(min_node((2, 2, 3))) == 0


def test_optimal_move_attains_the_value() -> None:
    for game in (sample_game(), trap_game(), nested_game()):
        move = optimal_move(game)
        assert move is not None
        assert isinstance(game, tuple)
        assert minimax(game[1][move]) == minimax(game)


def test_the_value_need_not_be_any_leaf_payoff_extreme() -> None:
    assert max(leaf_payoffs(trap_game())) == 100
    assert min(leaf_payoffs(trap_game())) == 0
    assert minimax(trap_game()) == 10


def test_leaf_payoffs_are_in_left_to_right_order() -> None:
    assert leaf_payoffs(sample_game()) == (3, 5, 2)
    assert leaf_payoffs(nested_game()) == (1, 8, 6, 2)


def test_depth_and_counts_on_hand_built_trees() -> None:
    assert game_depth(sample_game()) == 2
    assert game_node_count(sample_game()) == 5
    assert game_leaf_count(sample_game()) == 3
    assert game_depth(nested_game()) == 3
    assert game_node_count(nested_game()) == 8
    assert game_leaf_count(nested_game()) == 4


def test_strategy_counts_multiply_over_every_decision_node() -> None:
    assert max_strategy_count(sample_game()) == 2
    assert min_strategy_count(sample_game()) == 2
    assert max_strategy_count(nested_game()) == 4
    assert min_strategy_count(nested_game()) == 2
    assert max_strategy_count(min_node((1, 2))) == 1
    assert min_strategy_count(max_node((1, 2))) == 1


def test_strategy_value_matches_minimax_on_small_trees() -> None:
    for game in (sample_game(), trap_game(), nested_game()):
        assert strategy_value(game) == minimax(game)


def test_min_only_tree_has_one_max_strategy() -> None:
    game = min_node((game_leaf(5), min_node((game_leaf(1), game_leaf(2)))))
    assert minimax(game) == 1
    assert max_strategy_count(game) == 1
    assert min_strategy_count(game) == 4
    assert strategy_value(game) == 1


def test_full_binary_tree_counts_follow_the_powers_of_two() -> None:
    for depth in range(5):
        tree = full_binary_tree(depth, 7)
        assert minimax(tree) == 7
        assert game_depth(tree) == depth
        assert game_node_count(tree) == 2 ** (depth + 1) - 1
        assert game_leaf_count(tree) == 2**depth
        assert max_strategy_count(tree) == 2 ** (2**depth - 1)
        assert min_strategy_count(tree) == 1
    assert strategy_value(full_binary_tree(3, 7)) == 7


def test_game_trees_are_immutable_values() -> None:
    first = sample_game()
    second = sample_game()
    assert first == second
    assert hash(first) == hash(second)


def test_game_leaf_rejects_non_integers() -> None:
    with pytest.raises(ValueError, match="integer"):
        game_leaf(True)
    with pytest.raises(ValueError, match="integer"):
        game_leaf(1.5)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="integer"):
        game_leaf("3")  # type: ignore[arg-type]


def test_game_nodes_reject_bad_children() -> None:
    with pytest.raises(ValueError, match="at least one child"):
        max_node(())
    with pytest.raises(ValueError, match="at least one child"):
        min_node([])
    with pytest.raises(ValueError, match="sequence"):
        max_node("ab")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="sequence"):
        min_node(5)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="finite game tree"):
        max_node((game_leaf(1), "bad"))  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (3, True),
        (True, False),
        ("3", False),
        ((), False),
        ((1, 2, 3), False),
        (("other", (1,)), False),
        (("max", ()), False),
        (("max", 1), False),
        (("max", (1,)), True),
        (("min", (1, 2)), True),
        (("max", (True,)), False),
        (("max", (("min", (2,)),)), True),
    ],
)
def test_is_game(value: object, expected: bool) -> None:
    assert is_game(value) is expected


@pytest.mark.parametrize(
    "call",
    [
        lambda: minimax("bad"),
        lambda: optimal_move("bad"),
        lambda: leaf_payoffs("bad"),
        lambda: game_depth("bad"),
        lambda: game_node_count("bad"),
        lambda: game_leaf_count("bad"),
        lambda: max_strategy_count("bad"),
        lambda: min_strategy_count("bad"),
        lambda: strategy_value("bad"),
    ],
)
def test_game_functions_reject_non_games(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


def test_full_binary_tree_rejects_bad_depths() -> None:
    with pytest.raises(ValueError, match="depth"):
        full_binary_tree(-1)
    with pytest.raises(ValueError, match="depth"):
        full_binary_tree(True)
    with pytest.raises(ValueError, match="at most"):
        full_binary_tree(MAX_GAME_DEPTH + 1)


def test_strategy_enumeration_has_a_documented_limit() -> None:
    tree: Game = game_leaf(0)
    for _ in range(20):
        tree = max_node((tree, game_leaf(1)))
    assert max_strategy_count(tree) == 2**20
    assert 2**20 > MAX_STRATEGY_PAIRS
    with pytest.raises(ValueError, match="above the limit"):
        strategy_value(tree)
