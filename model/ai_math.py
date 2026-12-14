"""AI is math and math is AI: a finite, checkable reading.

The slogan is not a theorem. It has one part that can be stated exactly and one
part that is a stance:

- **Exact part.** A deterministic agent with finitely many states and actions is
  a finite function. A deterministic automaton is a finite transition table, and
  running it is a finite fold; its Myhill-Nerode quotient is a finite partition,
  so the minimal machine is a finite object too, and complement and the
  reachable product keep the class of finite automata closed under the Boolean
  language operations; the transformations induced by words form a finite
  transition monoid with at most `n ** n` elements, and language equality of two
  machines is decided on their reachable state pairs. A deterministic transducer is
  a pair of finite tables, one for the next state and one for the emitted
  symbol; running it emits while it folds. A Moore transducer labels states
  instead, so a run emits one more symbol than it reads. A finite learner searches a finite
  class of functions, and its capacity is measured by finite shattering. A proof
  is a finite sequence checked by a finite procedure, and finding one is a
  finite search; entailment is a finite truth-table check. A finite game tree is
  valued by structural recursion, and its pure strategies form a finite product.
  All are finite mathematical objects.
- **Interpretive part.** Calling that shared structure "AI" or "mathematics" is
  a choice of vocabulary. Nothing here claims that a program understands, that
  mathematics is conscious, or that the two words are synonyms in every sense.

The module implements the exact part only. ``AI_MATH.md`` records the boundary.
"""

from __future__ import annotations

import itertools
import math
from collections import deque
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import TypeGuard, cast

MAX_FEATURES = 4

MAX_ENTAILMENT_VARIABLES = 12

Formula = tuple[object, ...]


def _index(value: int, minimum: int, name: str) -> int:
    """Return ``value`` after checking that it is an integer of at least ``minimum``."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    if value < minimum:
        raise ValueError(f"{name} must be at least {minimum}, got {value}")
    return value


def _probability(value: float, name: str) -> float:
    """Return ``value`` after checking that it lies in ``[0, 1]``."""
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a number")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a number") from None
    if not math.isfinite(number) or not 0.0 <= number <= 1.0:
        raise ValueError(f"{name} must lie in [0, 1]")
    return number


def _open_probability(value: float, name: str) -> float:
    """Return ``value`` after checking that it lies strictly in ``(0, 1)``."""
    number = _probability(value, name)
    if number <= 0.0 or number >= 1.0:
        raise ValueError(f"{name} must lie strictly between 0 and 1")
    return number


# Finite agents --------------------------------------------------------------


@dataclass(frozen=True)
class FiniteAgent:
    """A deterministic agent with finite states and actions.

    The agent is a total function from ``states`` to ``actions``, stored as a
    table of ``(state, action)`` pairs. Because the domains are finite, the
    agent is a finite mathematical object.

    Attributes:
        states: Distinct state names.
        actions: Distinct action names.
        table: One ``(state, action)`` pair for every state.
    """

    states: tuple[str, ...]
    actions: tuple[str, ...]
    table: tuple[tuple[str, str], ...]

    def __post_init__(self) -> None:
        if not isinstance(self.states, tuple):
            raise ValueError("states must be a tuple")
        if not isinstance(self.actions, tuple):
            raise ValueError("actions must be a tuple")
        if not isinstance(self.table, tuple):
            raise ValueError("table must be a tuple")
        if not self.states:
            raise ValueError("states must not be empty")
        if not self.actions:
            raise ValueError("actions must not be empty")
        if any(not isinstance(state, str) for state in self.states):
            raise ValueError("states must be strings")
        if any(not isinstance(action, str) for action in self.actions):
            raise ValueError("actions must be strings")
        if len(set(self.states)) != len(self.states):
            raise ValueError("states must be unique")
        if len(set(self.actions)) != len(self.actions):
            raise ValueError("actions must be unique")

        keys: list[str] = []
        for entry in self.table:
            if not isinstance(entry, tuple) or len(entry) != 2:
                raise ValueError("table entries must be (state, action) pairs")
            key, value = entry
            if not isinstance(key, str) or not isinstance(value, str):
                raise ValueError("table entries must be string pairs")
            if value not in self.actions:
                raise ValueError(f"table value {value!r} is not an action")
            keys.append(key)
        if len(set(keys)) != len(keys):
            raise ValueError("table keys must be unique")
        if set(keys) != set(self.states):
            raise ValueError("table must assign exactly one action to every state")

    def act(self, state: str) -> str:
        """Return the action selected in ``state``.

        Raises:
            ValueError: If ``state`` is not a state of this agent.
        """
        for key, value in self.table:
            if key == state:
                return value
        raise ValueError(f"unknown state: {state!r}")

    def compose(self, other: FiniteAgent) -> FiniteAgent:
        """Return the composition ``self ∘ other``.

        Composition requires both agents to be endomorphisms on the same finite
        set, so ``states == actions``. The composition is again a finite agent.

        Raises:
            ValueError: If the agents do not share an endomorphism domain.
        """
        if self.states != other.states or self.actions != other.actions:
            raise ValueError("agents must share the same state and action sets")
        if self.states != self.actions:
            raise ValueError("composition requires actions to equal states")
        table = tuple((state, self.act(other.act(state))) for state in self.states)
        return FiniteAgent(self.states, self.actions, table)


def agent_count(n_states: int, n_actions: int) -> int:
    """Return the number of deterministic agents on the given finite sets.

    A policy is an arbitrary function from states to actions, so the count is
    ``n_actions ** n_states``.

    Raises:
        ValueError: If either size is not a positive integer.
    """
    n_states = _index(n_states, 1, "n_states")
    n_actions = _index(n_actions, 1, "n_actions")
    return int(n_actions**n_states)


def program_count(alphabet_size: int, length: int) -> int:
    """Return the number of programs of ``length`` symbols over an alphabet.

    A program is a finite string, hence a function from positions to symbols.
    There are ``alphabet_size ** length`` such strings; the empty program is
    counted once.

    Raises:
        ValueError: If ``alphabet_size`` is not positive or ``length`` is
            negative or not an integer.
    """
    alphabet_size = _index(alphabet_size, 1, "alphabet_size")
    length = _index(length, 0, "length")
    return int(alphabet_size**length)


# Finite machines ------------------------------------------------------------

_OPCODES = frozenset({"push", "load", "add", "mul", "halt"})


@dataclass(frozen=True)
class Instruction:
    """One instruction of a tiny stack machine.

    Attributes:
        opcode: One of ``push``, ``load``, ``add``, ``mul``, ``halt``.
        operand: The integer pushed by ``push``; ``None`` for other opcodes.
    """

    opcode: str
    operand: int | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.opcode, str):
            raise ValueError("opcode must be a string")
        if self.opcode not in _OPCODES:
            raise ValueError(f"unknown opcode: {self.opcode!r}")
        if self.opcode == "push":
            if isinstance(self.operand, bool) or not isinstance(self.operand, int):
                raise ValueError("push requires an integer operand")
        elif self.operand is not None:
            raise ValueError(f"opcode {self.opcode!r} does not take an operand")


def run_program(
    program: tuple[Instruction, ...],
    input_value: int,
    max_steps: int = 10_000,
) -> int | None:
    """Run a finite stack program on an integer input.

    The machine is deterministic: each step reads one instruction and updates a
    stack. ``halt`` returns the top of the stack. A missing ``halt``, a stack
    underflow, an empty stack at ``halt``, or an exhausted step budget returns
    ``None``.

    Args:
        program: Instruction sequence.
        input_value: Integer pushed by ``load``.
        max_steps: Maximum number of executed instructions.

    Raises:
        ValueError: If the program, input, or budget is invalid.
    """
    if not isinstance(program, tuple):
        raise ValueError("program must be a tuple")
    for instruction in program:
        if not isinstance(instruction, Instruction):
            raise ValueError("program entries must be instructions")
    if isinstance(input_value, bool) or not isinstance(input_value, int):
        raise ValueError("input must be an integer")
    max_steps = _index(max_steps, 1, "max_steps")

    stack: list[int] = []
    counter = 0
    steps = 0
    while counter < len(program) and steps < max_steps:
        instruction = program[counter]
        if instruction.opcode == "push":
            stack.append(cast(int, instruction.operand))
        elif instruction.opcode == "load":
            stack.append(input_value)
        elif instruction.opcode in ("add", "mul"):
            if len(stack) < 2:
                return None
            right = stack.pop()
            left = stack.pop()
            stack.append(left + right if instruction.opcode == "add" else left * right)
        else:
            return stack[-1] if stack else None
        counter += 1
        steps += 1
    return None


# Finite automata ------------------------------------------------------------

MAX_AUTOMATON_STATES = 8

MAX_AUTOMATON_SYMBOLS = 3

MAX_WORD_LENGTH = 16

MAX_TRANSITION_MONOID_SIZE = 4096


@dataclass(frozen=True)
class FiniteAutomaton:
    """A deterministic finite automaton over named states and symbols.

    The automaton is a finite function ``states × alphabet → states`` together
    with a start state and a set of accepting states. It is stored as a table
    of ``(state, symbol, next_state)`` triples, so every field is a finite
    object.

    Attributes:
        states: Distinct state names.
        alphabet: Distinct input symbols.
        transition: One ``(state, symbol, next_state)`` triple for every pair.
        start: The initial state.
        accepting: The accepting states.
    """

    states: tuple[str, ...]
    alphabet: tuple[str, ...]
    transition: tuple[tuple[str, str, str], ...]
    start: str
    accepting: tuple[str, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.states, tuple):
            raise ValueError("states must be a tuple")
        if not isinstance(self.alphabet, tuple):
            raise ValueError("alphabet must be a tuple")
        if not isinstance(self.transition, tuple):
            raise ValueError("transition must be a tuple")
        if not self.states:
            raise ValueError("states must not be empty")
        if not self.alphabet:
            raise ValueError("alphabet must not be empty")
        if any(not isinstance(state, str) for state in self.states):
            raise ValueError("states must be strings")
        if any(not isinstance(symbol, str) for symbol in self.alphabet):
            raise ValueError("symbols must be strings")
        if len(set(self.states)) != len(self.states):
            raise ValueError("states must be unique")
        if len(set(self.alphabet)) != len(self.alphabet):
            raise ValueError("symbols must be unique")
        if len(self.states) > MAX_AUTOMATON_STATES:
            raise ValueError(
                f"at most {MAX_AUTOMATON_STATES} states are supported, " f"got {len(self.states)}"
            )
        if len(self.alphabet) > MAX_AUTOMATON_SYMBOLS:
            raise ValueError(
                f"at most {MAX_AUTOMATON_SYMBOLS} symbols are supported, "
                f"got {len(self.alphabet)}"
            )

        assigned: set[tuple[str, str]] = set()
        for entry in self.transition:
            if not isinstance(entry, tuple) or len(entry) != 3:
                raise ValueError("transition entries must be (state, symbol, state) triples")
            source, symbol, target = entry
            if (
                not isinstance(source, str)
                or not isinstance(symbol, str)
                or not isinstance(target, str)
            ):
                raise ValueError("transition entries must be string triples")
            if source not in self.states:
                raise ValueError(f"transition source {source!r} is not a state")
            if symbol not in self.alphabet:
                raise ValueError(f"transition symbol {symbol!r} is not a symbol")
            if target not in self.states:
                raise ValueError(f"transition target {target!r} is not a state")
            if (source, symbol) in assigned:
                raise ValueError(f"duplicate transition for {(source, symbol)!r}")
            assigned.add((source, symbol))
        if len(assigned) != len(self.states) * len(self.alphabet):
            raise ValueError("transition must be total")

        if not isinstance(self.start, str) or self.start not in self.states:
            raise ValueError(f"start {self.start!r} is not a state")
        if not isinstance(self.accepting, tuple):
            raise ValueError("accepting must be a tuple")
        if any(not isinstance(state, str) for state in self.accepting):
            raise ValueError("accepting states must be strings")
        if len(set(self.accepting)) != len(self.accepting):
            raise ValueError("accepting states must be unique")
        if not set(self.accepting) <= set(self.states):
            raise ValueError("accepting states must be states")

    def step(self, state: str, symbol: str) -> str:
        """Return the state reached from ``state`` on ``symbol``.

        Raises:
            ValueError: If ``state`` or ``symbol`` is not part of the automaton.
        """
        for source, name, target in self.transition:
            if source == state and name == symbol:
                return target
        raise ValueError(f"unknown state or symbol: {(state, symbol)!r}")

    def run(self, word: Sequence[str]) -> str:
        """Return the state reached from the start state by ``word``.

        Raises:
            ValueError: If ``word`` is not a sequence of symbols, or contains a
                symbol outside the alphabet.
        """
        if isinstance(word, (str, bytes)) or not isinstance(word, Sequence):
            raise ValueError("word must be a sequence of symbols")
        state = self.start
        for symbol in word:
            state = self.step(state, symbol)
        return state

    def accepts(self, word: Sequence[str]) -> bool:
        """Return whether ``word`` ends in an accepting state.

        Raises:
            ValueError: If ``word`` is invalid.
        """
        return self.run(word) in self.accepting


def _require_automaton(automaton: object) -> FiniteAutomaton:
    """Return ``automaton`` after checking that it is a finite automaton."""
    if not isinstance(automaton, FiniteAutomaton):
        raise ValueError("automaton must be a FiniteAutomaton")
    return automaton


def _automaton_states(n_states: int) -> int:
    """Return ``n_states`` after checking the tractable state bound."""
    n_states = _index(n_states, 1, "n_states")
    if n_states > MAX_AUTOMATON_STATES:
        raise ValueError(f"n_states must be at most {MAX_AUTOMATON_STATES}, got {n_states}")
    return n_states


def _automaton_symbols(n_symbols: int) -> int:
    """Return ``n_symbols`` after checking the tractable alphabet bound."""
    n_symbols = _index(n_symbols, 1, "n_symbols")
    if n_symbols > MAX_AUTOMATON_SYMBOLS:
        raise ValueError(f"n_symbols must be at most {MAX_AUTOMATON_SYMBOLS}, got {n_symbols}")
    return n_symbols


def transition_count(n_states: int, n_symbols: int) -> int:
    """Return the number of transition tables on the given finite sets.

    Every ``(state, symbol)`` pair may map to any state, so the count is
    ``n_states ** (n_states * n_symbols)``.

    Raises:
        ValueError: If either size is outside the supported bounds.
    """
    n_states = _automaton_states(n_states)
    n_symbols = _automaton_symbols(n_symbols)
    count: int = n_states ** (n_states * n_symbols)
    return count


def automaton_count(n_states: int, n_symbols: int) -> int:
    """Return the number of deterministic automata on the given finite sets.

    The count is the number of transition tables times the number of start
    states times the number of accepting sets:
    ``n_states ** (n_states * n_symbols) * n_states * 2 ** n_states``.

    Raises:
        ValueError: If either size is outside the supported bounds.
    """
    n_states = _automaton_states(n_states)
    n_symbols = _automaton_symbols(n_symbols)
    count: int = n_states ** (n_states * n_symbols) * n_states * (1 << n_states)
    return count


def reachable_states(automaton: FiniteAutomaton) -> tuple[str, ...]:
    """Return the states reachable from the start state, in discovery order.

    Raises:
        ValueError: If ``automaton`` is not a finite automaton.
    """
    automaton = _require_automaton(automaton)
    order = [automaton.start]
    seen = {automaton.start}
    queue = deque([automaton.start])
    while queue:
        state = queue.popleft()
        for symbol in automaton.alphabet:
            target = automaton.step(state, symbol)
            if target not in seen:
                seen.add(target)
                order.append(target)
                queue.append(target)
    return tuple(order)


def distinguishing_word(
    automaton: FiniteAutomaton, first: str, second: str
) -> tuple[str, ...] | None:
    """Return a shortest word distinguishing two states, or ``None``.

    Two states are distinguished when running the same word from each ends in
    states of different acceptance. The search runs on the product of the
    automaton with itself, so it terminates after at most ``n**2`` pairs and
    returns a shortest word.

    Raises:
        ValueError: If the automaton or either state is invalid.
    """
    automaton = _require_automaton(automaton)
    if not isinstance(first, str) or first not in automaton.states:
        raise ValueError(f"unknown state: {first!r}")
    if not isinstance(second, str) or second not in automaton.states:
        raise ValueError(f"unknown state: {second!r}")
    if first == second:
        return None

    pair = (first, second)
    visited = {pair}
    queue: deque[tuple[tuple[str, str], tuple[str, ...]]] = deque([(pair, ())])
    while queue:
        (left, right), word = queue.popleft()
        if (left in automaton.accepting) != (right in automaton.accepting):
            return word
        for symbol in automaton.alphabet:
            target = (automaton.step(left, symbol), automaton.step(right, symbol))
            if target not in visited:
                visited.add(target)
                queue.append((target, word + (symbol,)))
    return None


def _nerode_classes(automaton: FiniteAutomaton) -> list[tuple[str, ...]]:
    """Return the Myhill-Nerode classes of reachable states, in discovery order."""
    automaton = _require_automaton(automaton)
    classes: list[list[str]] = []
    for state in reachable_states(automaton):
        for group in classes:
            if all(distinguishing_word(automaton, state, other) is None for other in group):
                group.append(state)
                break
        else:
            classes.append([state])
    return [tuple(group) for group in classes]


def nerode_state_count(automaton: FiniteAutomaton) -> int:
    """Return the number of Myhill-Nerode classes of reachable states.

    Two reachable states are equivalent when no word distinguishes them. The
    number of classes is the size of the minimal automaton for the language.

    Raises:
        ValueError: If ``automaton`` is not a finite automaton.
    """
    return len(_nerode_classes(automaton))


def minimize_automaton(automaton: FiniteAutomaton) -> FiniteAutomaton:
    """Return a minimal deterministic automaton for the same language.

    The construction quotients the reachable states by Myhill-Nerode
    equivalence. Unreachable states are dropped, equivalent states are merged,
    and the result has exactly :func:`nerode_state_count` states. The result is
    deterministic and total over the same alphabet.

    Raises:
        ValueError: If ``automaton`` is not a finite automaton.
    """
    automaton = _require_automaton(automaton)
    classes = _nerode_classes(automaton)
    names = {state: f"m{index}" for index, group in enumerate(classes) for state in group}
    states = tuple(f"m{index}" for index in range(len(classes)))
    transition: list[tuple[str, str, str]] = []
    for index, group in enumerate(classes):
        representative = group[0]
        for symbol in automaton.alphabet:
            target = automaton.step(representative, symbol)
            transition.append((f"m{index}", symbol, names[target]))
    accepting = tuple(
        f"m{index}" for index, group in enumerate(classes) if group[0] in automaton.accepting
    )
    return FiniteAutomaton(
        states,
        automaton.alphabet,
        tuple(transition),
        names[automaton.start],
        accepting,
    )


def is_minimal(automaton: FiniteAutomaton) -> bool:
    """Return whether every state is reachable and no two are equivalent.

    Raises:
        ValueError: If ``automaton`` is not a finite automaton.
    """
    automaton = _require_automaton(automaton)
    reachable = reachable_states(automaton)
    return len(reachable) == len(automaton.states) and nerode_state_count(automaton) == len(
        automaton.states
    )


def transition_monoid(automaton: FiniteAutomaton) -> frozenset[tuple[int, ...]]:
    """Return the transition monoid of a finite automaton.

    Each input word induces a transformation of the state set, mapping every
    state to the state reached by running the word from it. The transition
    monoid is the set of all such transformations, including the identity of
    the empty word, closed under composition. Transformations are tuples of
    state indices in the order of ``automaton.states``.

    The search is a breadth-first closure over the alphabet's transformations
    and stops with an error above :data:`MAX_TRANSITION_MONOID_SIZE`.

    Raises:
        ValueError: If ``automaton`` is not a finite automaton, or the monoid
            exceeds the supported size.
    """
    automaton = _require_automaton(automaton)
    positions = {state: index for index, state in enumerate(automaton.states)}
    generators = tuple(
        tuple(positions[automaton.step(state, symbol)] for state in automaton.states)
        for symbol in automaton.alphabet
    )
    identity = tuple(range(len(automaton.states)))
    monoid = {identity}
    queue = deque([identity])
    while queue:
        transformation = queue.popleft()
        for generator in generators:
            composed = tuple(generator[image] for image in transformation)
            if composed not in monoid:
                monoid.add(composed)
                if len(monoid) > MAX_TRANSITION_MONOID_SIZE:
                    raise ValueError(
                        "transition monoid exceeds " f"{MAX_TRANSITION_MONOID_SIZE} elements"
                    )
                queue.append(composed)
    return frozenset(monoid)


def transition_monoid_size(automaton: FiniteAutomaton) -> int:
    """Return the number of transformations in the transition monoid.

    Raises:
        ValueError: If ``automaton`` is not a finite automaton, or the monoid
            exceeds :data:`MAX_TRANSITION_MONOID_SIZE`.
    """
    return len(transition_monoid(automaton))


def syntactic_monoid(automaton: FiniteAutomaton) -> frozenset[tuple[int, ...]]:
    """Return the syntactic monoid of the language as a set of transformations.

    The syntactic monoid of a regular language is the transition monoid of its
    minimal deterministic automaton. Minimizing first removes unreachable and
    equivalent states, so the result depends only on the language: two minimal
    machines for the same language give monoids that differ only by relabeling
    the states, hence have the same cardinality. Transformations are tuples of
    state indices in the order of the minimal machine's states.

    Raises:
        ValueError: If ``automaton`` is not a finite automaton, or the monoid
            exceeds :data:`MAX_TRANSITION_MONOID_SIZE`.
    """
    return transition_monoid(minimize_automaton(automaton))


def syntactic_monoid_size(automaton: FiniteAutomaton) -> int:
    """Return the number of elements in the syntactic monoid of the language.

    The size is a language invariant: machines with redundant or unreachable
    states can have larger transition monoids, but minimization removes those
    states before the monoid is computed.

    Raises:
        ValueError: If ``automaton`` is not a finite automaton, or the monoid
            exceeds :data:`MAX_TRANSITION_MONOID_SIZE`.
    """
    return len(syntactic_monoid(automaton))


def accepted_words_of_length(automaton: FiniteAutomaton, length: int) -> int:
    """Return the number of accepted words of the given length.

    The count is exact: a dynamic program tracks how many words reach each
    state after each symbol.

    Raises:
        ValueError: If the automaton is invalid, or ``length`` is outside
            ``0..MAX_WORD_LENGTH``.
    """
    automaton = _require_automaton(automaton)
    length = _index(length, 0, "length")
    if length > MAX_WORD_LENGTH:
        raise ValueError(f"length must be at most {MAX_WORD_LENGTH}, got {length}")
    counts = dict.fromkeys(automaton.states, 0)
    counts[automaton.start] = 1
    for _ in range(length):
        next_counts = dict.fromkeys(automaton.states, 0)
        for state, count in counts.items():
            if count:
                for symbol in automaton.alphabet:
                    next_counts[automaton.step(state, symbol)] += count
        counts = next_counts
    return sum(counts[state] for state in automaton.accepting)


# Regular-language operations ------------------------------------------------


def complement_automaton(automaton: FiniteAutomaton) -> FiniteAutomaton:
    """Return an automaton accepting exactly the words the input rejects.

    The transition table is unchanged and the accepting set is replaced by its
    complement within the state set.

    Raises:
        ValueError: If ``automaton`` is not a finite automaton.
    """
    automaton = _require_automaton(automaton)
    accepting = frozenset(automaton.accepting)
    return FiniteAutomaton(
        automaton.states,
        automaton.alphabet,
        automaton.transition,
        automaton.start,
        tuple(state for state in automaton.states if state not in accepting),
    )


def derivative_automaton(automaton: FiniteAutomaton, word: Sequence[str]) -> FiniteAutomaton:
    """Return the derivative of the automaton's language by ``word``.

    The derivative accepts exactly the suffixes ``suffix`` for which
    ``word + suffix`` is accepted. The transition table and accepting set are
    unchanged and the start state becomes the state reached by ``word``, so the
    empty word is accepted exactly when the original accepts ``word``.

    Raises:
        ValueError: If ``automaton`` is not a finite automaton, or ``word`` is
            not a sequence of input symbols.
    """
    automaton = _require_automaton(automaton)
    return FiniteAutomaton(
        automaton.states,
        automaton.alphabet,
        automaton.transition,
        automaton.run(word),
        automaton.accepting,
    )


def _reachable_pairs(left: FiniteAutomaton, right: FiniteAutomaton) -> tuple[
    list[tuple[str, str]],
    dict[tuple[str, str], tuple[tuple[str, str], str] | None],
]:
    """Return the reachable state pairs of two automata and their BFS parents.

    Both automata must be valid and share an alphabet. ``parent[pair]`` is
    either ``None`` for the start pair or the pair it was discovered from
    together with the symbol that led there.

    Raises:
        ValueError: If an input is not an automaton, the alphabets differ, or
            more than :data:`MAX_AUTOMATON_STATES` pairs are reachable.
    """
    left = _require_automaton(left)
    right = _require_automaton(right)
    if set(left.alphabet) != set(right.alphabet):
        raise ValueError("automata must use the same alphabet")

    start = (left.start, right.start)
    pairs: list[tuple[str, str]] = [start]
    parent: dict[tuple[str, str], tuple[tuple[str, str], str] | None] = {start: None}
    cursor = 0
    while cursor < len(pairs):
        first, second = pairs[cursor]
        cursor += 1
        for symbol in left.alphabet:
            target = (left.step(first, symbol), right.step(second, symbol))
            if target not in parent:
                parent[target] = ((first, second), symbol)
                pairs.append(target)
                if len(pairs) > MAX_AUTOMATON_STATES:
                    raise ValueError(
                        "product automaton has more than "
                        f"{MAX_AUTOMATON_STATES} reachable states"
                    )
    return pairs, parent


def equivalent_automata(left: FiniteAutomaton, right: FiniteAutomaton) -> bool:
    """Return whether two automata accept exactly the same words.

    Every word drives the pair of runs to a reachable pair of states, so the
    languages are equal exactly when the two accepting predicates agree on all
    reachable pairs. This checks that finite set directly.

    Raises:
        ValueError: If an input is not an automaton, the alphabets differ, or
            more than :data:`MAX_AUTOMATON_STATES` pairs are reachable.
    """
    left = _require_automaton(left)
    right = _require_automaton(right)
    pairs, _ = _reachable_pairs(left, right)
    return all((first in left.accepting) == (second in right.accepting) for first, second in pairs)


def distinguishing_word_between(
    left: FiniteAutomaton, right: FiniteAutomaton
) -> tuple[str, ...] | None:
    """Return a shortest word accepted by exactly one automaton, or ``None``.

    A breadth-first search over reachable state pairs visits them in order of
    increasing word length, so the first pair whose accepting predicates differ
    yields a shortest distinguishing word. ``None`` means the two languages are
    equal.

    Raises:
        ValueError: If an input is not an automaton, the alphabets differ, or
            more than :data:`MAX_AUTOMATON_STATES` pairs are reachable.
    """
    left = _require_automaton(left)
    right = _require_automaton(right)
    pairs, parent = _reachable_pairs(left, right)
    for pair in pairs:
        first, second = pair
        if (first in left.accepting) != (second in right.accepting):
            word: list[str] = []
            edge = parent[pair]
            while edge is not None:
                previous, symbol = edge
                word.append(symbol)
                edge = parent[previous]
            return tuple(reversed(word))
    return None


def _product_automaton(
    left: FiniteAutomaton,
    right: FiniteAutomaton,
    keep: Callable[[bool, bool], bool],
) -> FiniteAutomaton:
    """Return the reachable product automaton with accepting predicate ``keep``."""
    left = _require_automaton(left)
    right = _require_automaton(right)
    pairs, _ = _reachable_pairs(left, right)

    names = {pair: f"p{i}" for i, pair in enumerate(pairs)}
    states = tuple(names[pair] for pair in pairs)
    transition: list[tuple[str, str, str]] = []
    for first, second in pairs:
        source = names[(first, second)]
        for symbol in left.alphabet:
            target = (left.step(first, symbol), right.step(second, symbol))
            transition.append((source, symbol, names[target]))
    accepting = tuple(
        names[(first, second)]
        for first, second in pairs
        if keep(first in left.accepting, second in right.accepting)
    )
    return FiniteAutomaton(
        states,
        left.alphabet,
        tuple(transition),
        names[(left.start, right.start)],
        accepting,
    )


def union_automata(left: FiniteAutomaton, right: FiniteAutomaton) -> FiniteAutomaton:
    """Return an automaton accepting the union of the two languages.

    The construction is the reachable product of the two machines; a word is
    accepted when either side accepts it.

    Raises:
        ValueError: If an input is not an automaton, the alphabets differ, or
            the reachable product exceeds :data:`MAX_AUTOMATON_STATES`.
    """
    return _product_automaton(left, right, lambda a, b: a or b)


def intersection_automata(left: FiniteAutomaton, right: FiniteAutomaton) -> FiniteAutomaton:
    """Return an automaton accepting the intersection of the two languages.

    A word is accepted when both sides accept it.

    Raises:
        ValueError: If an input is not an automaton, the alphabets differ, or
            the reachable product exceeds :data:`MAX_AUTOMATON_STATES`.
    """
    return _product_automaton(left, right, lambda a, b: a and b)


def difference_automata(left: FiniteAutomaton, right: FiniteAutomaton) -> FiniteAutomaton:
    """Return an automaton accepting words in ``left`` but not in ``right``.

    Raises:
        ValueError: If an input is not an automaton, the alphabets differ, or
            the reachable product exceeds :data:`MAX_AUTOMATON_STATES`.
    """
    return _product_automaton(left, right, lambda a, b: a and not b)


def symmetric_difference_automata(left: FiniteAutomaton, right: FiniteAutomaton) -> FiniteAutomaton:
    """Return an automaton accepting words in exactly one of the languages.

    Raises:
        ValueError: If an input is not an automaton, the alphabets differ, or
            the reachable product exceeds :data:`MAX_AUTOMATON_STATES`.
    """
    return _product_automaton(left, right, lambda a, b: a != b)


# Finite transducers ---------------------------------------------------------


@dataclass(frozen=True)
class MealyMachine:
    """A deterministic finite-state transducer over named states and symbols.

    A Mealy machine reads an input symbol, emits an output symbol, and moves to
    a next state. It is a pair of finite functions

    ``delta: states x inputs -> states`` and
    ``lambda: states x inputs -> outputs``,

    together with a start state. Every component is finite.
    """

    states: tuple[str, ...]
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    transition: tuple[tuple[str, str, str], ...]
    emission: tuple[tuple[str, str, str], ...]
    start: str

    def __post_init__(self) -> None:
        if not isinstance(self.states, tuple):
            raise ValueError("states must be a tuple")
        if not isinstance(self.inputs, tuple):
            raise ValueError("inputs must be a tuple")
        if not isinstance(self.outputs, tuple):
            raise ValueError("outputs must be a tuple")
        if not isinstance(self.transition, tuple):
            raise ValueError("transition must be a tuple")
        if not isinstance(self.emission, tuple):
            raise ValueError("emission must be a tuple")
        if not self.states:
            raise ValueError("states must not be empty")
        if not self.inputs:
            raise ValueError("inputs must not be empty")
        if not self.outputs:
            raise ValueError("outputs must not be empty")
        if any(not isinstance(state, str) for state in self.states):
            raise ValueError("states must be strings")
        if any(not isinstance(symbol, str) for symbol in self.inputs):
            raise ValueError("inputs must be strings")
        if any(not isinstance(symbol, str) for symbol in self.outputs):
            raise ValueError("outputs must be strings")
        if len(set(self.states)) != len(self.states):
            raise ValueError("states must be unique")
        if len(set(self.inputs)) != len(self.inputs):
            raise ValueError("inputs must be unique")
        if len(set(self.outputs)) != len(self.outputs):
            raise ValueError("outputs must be unique")
        if len(self.states) > MAX_AUTOMATON_STATES:
            raise ValueError(
                f"at most {MAX_AUTOMATON_STATES} states are supported, got {len(self.states)}"
            )
        if len(self.inputs) > MAX_AUTOMATON_SYMBOLS:
            raise ValueError(
                f"at most {MAX_AUTOMATON_SYMBOLS} inputs are supported, got {len(self.inputs)}"
            )
        if len(self.outputs) > MAX_AUTOMATON_SYMBOLS:
            raise ValueError(
                f"at most {MAX_AUTOMATON_SYMBOLS} outputs are supported, got {len(self.outputs)}"
            )

        assigned: set[tuple[str, str]] = set()
        for entry in self.transition:
            if not isinstance(entry, tuple) or len(entry) != 3:
                raise ValueError("transition entries must be (state, input, state) triples")
            source, symbol, target = entry
            if (
                not isinstance(source, str)
                or not isinstance(symbol, str)
                or not isinstance(target, str)
            ):
                raise ValueError("transition entries must be string triples")
            if source not in self.states:
                raise ValueError(f"transition source {source!r} is not a state")
            if symbol not in self.inputs:
                raise ValueError(f"transition input {symbol!r} is not an input")
            if target not in self.states:
                raise ValueError(f"transition target {target!r} is not a state")
            if (source, symbol) in assigned:
                raise ValueError(f"duplicate transition for {(source, symbol)!r}")
            assigned.add((source, symbol))
        if len(assigned) != len(self.states) * len(self.inputs):
            raise ValueError("transition must be total")

        assigned.clear()
        for entry in self.emission:
            if not isinstance(entry, tuple) or len(entry) != 3:
                raise ValueError("emission entries must be (state, input, output) triples")
            source, symbol, output = entry
            if (
                not isinstance(source, str)
                or not isinstance(symbol, str)
                or not isinstance(output, str)
            ):
                raise ValueError("emission entries must be string triples")
            if source not in self.states:
                raise ValueError(f"emission source {source!r} is not a state")
            if symbol not in self.inputs:
                raise ValueError(f"emission input {symbol!r} is not an input")
            if output not in self.outputs:
                raise ValueError(f"emission output {output!r} is not an output")
            if (source, symbol) in assigned:
                raise ValueError(f"duplicate emission for {(source, symbol)!r}")
            assigned.add((source, symbol))
        if len(assigned) != len(self.states) * len(self.inputs):
            raise ValueError("emission must be total")

        if not isinstance(self.start, str) or self.start not in self.states:
            raise ValueError(f"start {self.start!r} is not a state")

    def step(self, state: str, symbol: str) -> str:
        """Return the next state reached from ``state`` on ``symbol``.

        Raises:
            ValueError: If ``state`` or ``symbol`` is not part of the machine.
        """
        for source, name, target in self.transition:
            if source == state and name == symbol:
                return target
        raise ValueError(f"unknown state or input: {(state, symbol)!r}")

    def emit(self, state: str, symbol: str) -> str:
        """Return the output emitted from ``state`` on ``symbol``.

        Raises:
            ValueError: If ``state`` or ``symbol`` is not part of the machine.
        """
        for source, name, output in self.emission:
            if source == state and name == symbol:
                return output
        raise ValueError(f"unknown state or input: {(state, symbol)!r}")

    def state_after(self, word: Sequence[str]) -> str:
        """Return the state reached after reading ``word``.

        Raises:
            ValueError: If ``word`` is not a sequence of symbols, or contains a
                symbol outside the input alphabet.
        """
        if isinstance(word, (str, bytes)) or not isinstance(word, Sequence):
            raise ValueError("word must be a sequence of symbols")
        state = self.start
        for symbol in word:
            state = self.step(state, symbol)
        return state

    def run(self, word: Sequence[str]) -> tuple[str, ...]:
        """Return the output word emitted while reading ``word``.

        The output word has the same length as the input word: one symbol is
        emitted on each transition.

        Raises:
            ValueError: If ``word`` is invalid.
        """
        if isinstance(word, (str, bytes)) or not isinstance(word, Sequence):
            raise ValueError("word must be a sequence of symbols")
        state = self.start
        emitted: list[str] = []
        for symbol in word:
            emitted.append(self.emit(state, symbol))
            state = self.step(state, symbol)
        return tuple(emitted)

    def compose(self, first: MealyMachine) -> MealyMachine:
        """Return ``self`` after ``first``, the cascade composition.

        ``first`` must emit exactly the inputs of ``self``. The composed
        machine reads an input, runs ``first``, feeds its output into ``self``,
        and returns ``self``'s output. The product of the state sets is bounded
        by :data:`MAX_AUTOMATON_STATES`; larger products are rejected.

        Raises:
            ValueError: If ``first`` is not a machine, its outputs do not match
                this machine's inputs, or the product has too many states.
        """
        if not isinstance(first, MealyMachine):
            raise ValueError("first must be a MealyMachine")
        if tuple(first.outputs) != tuple(self.inputs):
            raise ValueError("first outputs must equal second inputs")
        product_size = len(first.states) * len(self.states)
        if product_size > MAX_AUTOMATON_STATES:
            raise ValueError(
                f"composed machine would have {product_size} states, "
                f"at most {MAX_AUTOMATON_STATES} are supported"
            )

        pairs = [(left, right) for left in first.states for right in self.states]
        names = {pair: f"c{index}" for index, pair in enumerate(pairs)}
        states = tuple(names[pair] for pair in pairs)
        transition: list[tuple[str, str, str]] = []
        emission: list[tuple[str, str, str]] = []
        for left, right in pairs:
            source = names[(left, right)]
            for symbol in first.inputs:
                middle = first.emit(left, symbol)
                moved = (first.step(left, symbol), self.step(right, middle))
                transition.append((source, symbol, names[moved]))
                emission.append((source, symbol, self.emit(right, middle)))
        return MealyMachine(
            states,
            tuple(first.inputs),
            tuple(self.outputs),
            tuple(transition),
            tuple(emission),
            names[(first.start, self.start)],
        )


def _automaton_outputs(n_outputs: int) -> int:
    """Return ``n_outputs`` after checking the tractable output bound."""
    n_outputs = _index(n_outputs, 1, "n_outputs")
    if n_outputs > MAX_AUTOMATON_SYMBOLS:
        raise ValueError(f"n_outputs must be at most {MAX_AUTOMATON_SYMBOLS}, got {n_outputs}")
    return n_outputs


def mealy_table_count(n_states: int, n_inputs: int, n_outputs: int) -> int:
    """Return the number of combined Mealy tables on the given finite sets.

    A table maps every ``(state, input)`` pair to one ``(next_state, output)``
    pair, so the count is ``(n_states * n_outputs) ** (n_states * n_inputs)``.

    Raises:
        ValueError: If a size is outside the supported bounds.
    """
    n_states = _automaton_states(n_states)
    n_inputs = _automaton_symbols(n_inputs)
    n_outputs = _automaton_outputs(n_outputs)
    count: int = (n_states * n_outputs) ** (n_states * n_inputs)
    return count


def mealy_count(n_states: int, n_inputs: int, n_outputs: int) -> int:
    """Return the number of Mealy machines on the given finite sets.

    The count is the number of tables times the number of start states:
    ``n_states * (n_states * n_outputs) ** (n_states * n_inputs)``.

    Raises:
        ValueError: If a size is outside the supported bounds.
    """
    n_states = _automaton_states(n_states)
    n_inputs = _automaton_symbols(n_inputs)
    n_outputs = _automaton_outputs(n_outputs)
    count: int = n_states * (n_states * n_outputs) ** (n_states * n_inputs)
    return count


@dataclass(frozen=True)
class MooreMachine:
    """A deterministic finite-state Moore machine.

    Outputs depend only on the current state. A machine is a finite transition
    table, a finite output table on states, and a start state

    ``delta: states x inputs -> states`` and ``lambda: states -> outputs``.

    Reading the empty word yields the start state's output, so a word of length
    ``n`` produces ``n + 1`` output symbols.
    """

    states: tuple[str, ...]
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    transition: tuple[tuple[str, str, str], ...]
    output: tuple[tuple[str, str], ...]
    start: str

    def __post_init__(self) -> None:
        if not isinstance(self.states, tuple):
            raise ValueError("states must be a tuple")
        if not isinstance(self.inputs, tuple):
            raise ValueError("inputs must be a tuple")
        if not isinstance(self.outputs, tuple):
            raise ValueError("outputs must be a tuple")
        if not isinstance(self.transition, tuple):
            raise ValueError("transition must be a tuple")
        if not isinstance(self.output, tuple):
            raise ValueError("output must be a tuple")
        if not self.states:
            raise ValueError("states must not be empty")
        if not self.inputs:
            raise ValueError("inputs must not be empty")
        if not self.outputs:
            raise ValueError("outputs must not be empty")
        if any(not isinstance(state, str) for state in self.states):
            raise ValueError("states must be strings")
        if any(not isinstance(symbol, str) for symbol in self.inputs):
            raise ValueError("inputs must be strings")
        if any(not isinstance(symbol, str) for symbol in self.outputs):
            raise ValueError("outputs must be strings")
        if len(set(self.states)) != len(self.states):
            raise ValueError("states must be unique")
        if len(set(self.inputs)) != len(self.inputs):
            raise ValueError("inputs must be unique")
        if len(set(self.outputs)) != len(self.outputs):
            raise ValueError("outputs must be unique")
        if len(self.states) > MAX_AUTOMATON_STATES:
            raise ValueError(
                f"at most {MAX_AUTOMATON_STATES} states are supported, got {len(self.states)}"
            )
        if len(self.inputs) > MAX_AUTOMATON_SYMBOLS:
            raise ValueError(
                f"at most {MAX_AUTOMATON_SYMBOLS} inputs are supported, got {len(self.inputs)}"
            )
        if len(self.outputs) > MAX_AUTOMATON_SYMBOLS:
            raise ValueError(
                f"at most {MAX_AUTOMATON_SYMBOLS} outputs are supported, got {len(self.outputs)}"
            )

        assigned: set[tuple[str, str]] = set()
        for entry in self.transition:
            if not isinstance(entry, tuple) or len(entry) != 3:
                raise ValueError("transition entries must be (state, input, state) triples")
            source, symbol, target = entry
            if (
                not isinstance(source, str)
                or not isinstance(symbol, str)
                or not isinstance(target, str)
            ):
                raise ValueError("transition entries must be string triples")
            if source not in self.states:
                raise ValueError(f"transition source {source!r} is not a state")
            if symbol not in self.inputs:
                raise ValueError(f"transition input {symbol!r} is not an input")
            if target not in self.states:
                raise ValueError(f"transition target {target!r} is not a state")
            if (source, symbol) in assigned:
                raise ValueError(f"duplicate transition for {(source, symbol)!r}")
            assigned.add((source, symbol))
        if len(assigned) != len(self.states) * len(self.inputs):
            raise ValueError("transition must be total")

        labelled: set[str] = set()
        for labellisation in self.output:
            if not isinstance(labellisation, tuple) or len(labellisation) != 2:
                raise ValueError("output entries must be (state, output) pairs")
            state, output = labellisation
            if not isinstance(state, str) or not isinstance(output, str):
                raise ValueError("output entries must be string pairs")
            if state not in self.states:
                raise ValueError(f"output state {state!r} is not a state")
            if output not in self.outputs:
                raise ValueError(f"output value {output!r} is not an output")
            if state in labelled:
                raise ValueError(f"duplicate output for {state!r}")
            labelled.add(state)
        if len(labelled) != len(self.states):
            raise ValueError("output must be total")

        if not isinstance(self.start, str) or self.start not in self.states:
            raise ValueError(f"start {self.start!r} is not a state")

    def step(self, state: str, symbol: str) -> str:
        """Return the next state reached from ``state`` on ``symbol``.

        Raises:
            ValueError: If ``state`` or ``symbol`` is not part of the machine.
        """
        for source, name, target in self.transition:
            if source == state and name == symbol:
                return target
        raise ValueError(f"unknown state or input: {(state, symbol)!r}")

    def emit(self, state: str) -> str:
        """Return the output of ``state``.

        Raises:
            ValueError: If ``state`` is not part of the machine.
        """
        for name, output in self.output:
            if name == state:
                return output
        raise ValueError(f"unknown state: {state!r}")

    def state_after(self, word: Sequence[str]) -> str:
        """Return the state reached after reading ``word``.

        Raises:
            ValueError: If ``word`` is not a sequence of symbols, or contains a
                symbol outside the input alphabet.
        """
        if isinstance(word, (str, bytes)) or not isinstance(word, Sequence):
            raise ValueError("word must be a sequence of symbols")
        state = self.start
        for symbol in word:
            state = self.step(state, symbol)
        return state

    def run(self, word: Sequence[str]) -> tuple[str, ...]:
        """Return the outputs along the run, starting from the start state.

        A word of length ``n`` produces ``n + 1`` outputs: the start state's
        output, then one output for each symbol read.

        Raises:
            ValueError: If ``word`` is invalid.
        """
        if isinstance(word, (str, bytes)) or not isinstance(word, Sequence):
            raise ValueError("word must be a sequence of symbols")
        state = self.start
        emitted = [self.emit(state)]
        for symbol in word:
            state = self.step(state, symbol)
            emitted.append(self.emit(state))
        return tuple(emitted)

    def compose(self, first: MooreMachine) -> MooreMachine:
        """Return ``self`` after ``first``, the cascade composition.

        ``first`` must emit exactly the inputs of ``self``. The composed
        machine reads an input, runs ``first``, feeds its output into ``self``,
        and reports the state of ``self``, so its output depends only on the
        composed state. The product of the state sets is bounded by
        :data:`MAX_AUTOMATON_STATES`; larger products are rejected.

        Raises:
            ValueError: If ``first`` is not a machine, its outputs do not match
                this machine's inputs, or the product has too many states.
        """
        if not isinstance(first, MooreMachine):
            raise ValueError("first must be a MooreMachine")
        if tuple(first.outputs) != tuple(self.inputs):
            raise ValueError("first outputs must equal second inputs")
        product_size = len(first.states) * len(self.states)
        if product_size > MAX_AUTOMATON_STATES:
            raise ValueError(
                f"composed machine would have {product_size} states, "
                f"at most {MAX_AUTOMATON_STATES} are supported"
            )

        pairs = [(left, right) for left in first.states for right in self.states]
        names = {pair: f"c{index}" for index, pair in enumerate(pairs)}
        states = tuple(names[pair] for pair in pairs)
        transition: list[tuple[str, str, str]] = []
        output: list[tuple[str, str]] = []
        for left, right in pairs:
            source = names[(left, right)]
            output.append((source, self.emit(right)))
            for symbol in first.inputs:
                middle = first.emit(left)
                moved = (first.step(left, symbol), self.step(right, middle))
                transition.append((source, symbol, names[moved]))
        return MooreMachine(
            states,
            tuple(first.inputs),
            tuple(self.outputs),
            tuple(transition),
            tuple(output),
            names[(first.start, self.start)],
        )


def moore_table_count(n_states: int, n_inputs: int, n_outputs: int) -> int:
    """Return the number of Moore tables on the given finite sets.

    A table pairs a transition table, mapping every ``(state, input)`` pair to a
    next state, with an output table, mapping every state to an output. The
    count is ``n_states ** (n_states * n_inputs) * n_outputs ** n_states``.

    Raises:
        ValueError: If a size is outside the supported bounds.
    """
    n_states = _automaton_states(n_states)
    n_inputs = _automaton_symbols(n_inputs)
    n_outputs = _automaton_outputs(n_outputs)
    count: int = (n_states ** (n_states * n_inputs)) * (n_outputs**n_states)
    return count


def moore_count(n_states: int, n_inputs: int, n_outputs: int) -> int:
    """Return the number of Moore machines on the given finite sets.

    The count is the number of tables times the number of start states:
    ``n_states * n_states ** (n_states * n_inputs) * n_outputs ** n_states``.

    Raises:
        ValueError: If a size is outside the supported bounds.
    """
    return _automaton_states(n_states) * moore_table_count(n_states, n_inputs, n_outputs)


# Finite learners ------------------------------------------------------------


def _features(n: int) -> int:
    """Return ``n`` after checking the tractable feature bound."""
    n = _index(n, 1, "n")
    if n > MAX_FEATURES:
        raise ValueError(f"n must be at most {MAX_FEATURES}, got {n}")
    return n


def hypothesis_count(n: int) -> int:
    """Return the number of Boolean functions on ``n`` Boolean features.

    A truth table on ``n`` bits has ``2**n`` entries, so there are
    ``2**(2**n)`` such functions.

    Raises:
        ValueError: If ``n`` is outside ``1..MAX_FEATURES``.
    """
    n = _features(n)
    return int(2 ** (2**n))


def truth_table(index: int, n: int) -> tuple[bool, ...]:
    """Return the ``index``-th truth table on ``n`` Boolean features.

    Bit ``i`` of ``index`` is the output on the input whose little-endian value
    is ``i``.

    Raises:
        ValueError: If ``n`` or ``index`` is out of range.
    """
    n = _features(n)
    index = _index(index, 0, "index")
    size = 1 << n
    if index >= 1 << size:
        raise ValueError(f"index must be less than {1 << size}, got {index}")
    return tuple(bool((index >> position) & 1) for position in range(size))


def predict(table: Sequence[bool], inputs: Sequence[bool]) -> bool:
    """Return the truth table's output on ``inputs``.

    The input order is little-endian: the first input is the least significant
    bit of the row index.

    Raises:
        ValueError: If the inputs are empty, non-Boolean, or the table size is
            not ``2**len(inputs)``.
    """
    if not inputs:
        raise ValueError("inputs must not be empty")
    if len(table) != 1 << len(inputs):
        raise ValueError("table length must equal 2**len(inputs)")
    row = 0
    for position, value in enumerate(inputs):
        if not isinstance(value, bool):
            raise ValueError("inputs entries must be booleans")
        if value:
            row |= 1 << position
    return bool(table[row])


def _samples(
    samples: Sequence[tuple[Sequence[bool], bool]], n: int
) -> tuple[tuple[tuple[bool, ...], bool], ...]:
    """Return validated ``(inputs, label)`` samples for ``n`` features."""
    normalized: list[tuple[tuple[bool, ...], bool]] = []
    for sample in samples:
        try:
            inputs, label = sample
        except (TypeError, ValueError):
            raise ValueError("each sample must be an (inputs, label) pair") from None
        try:
            inputs = tuple(inputs)
        except TypeError:
            raise ValueError("sample inputs must be a sequence") from None
        if len(inputs) != n:
            raise ValueError(f"each sample must have {n} inputs")
        if any(not isinstance(value, bool) for value in inputs):
            raise ValueError("sample inputs must be booleans")
        if not isinstance(label, bool):
            raise ValueError("sample labels must be booleans")
        normalized.append((inputs, label))
    return tuple(normalized)


def consistent_with(
    table: Sequence[bool],
    samples: Sequence[tuple[Sequence[bool], bool]],
) -> bool:
    """Return whether ``table`` agrees with every sample.

    An empty sample set is vacuously consistent.
    """
    for inputs, label in samples:
        if predict(table, inputs) != label:
            return False
    return True


def learn_hypothesis(
    n: int,
    samples: Sequence[tuple[Sequence[bool], bool]],
) -> tuple[bool, ...] | None:
    """Return the first truth table on ``n`` features consistent with ``samples``.

    Learning is a finite search over a finite function class. The first
    consistent function is returned; ``None`` means that no function in the
    class fits the labels.

    Raises:
        ValueError: If ``n`` or a sample is invalid.
    """
    n = _features(n)
    normalized = _samples(samples, n)
    for index in range(hypothesis_count(n)):
        table = truth_table(index, n)
        if consistent_with(table, normalized):
            return table
    return None


def version_space(
    n: int,
    samples: Sequence[tuple[Sequence[bool], bool]],
) -> tuple[tuple[bool, ...], ...]:
    """Return every truth table on ``n`` features consistent with ``samples``.

    The version space is the exact set of hypotheses that survive the data. An
    empty sample set returns the whole class.

    Raises:
        ValueError: If ``n`` or a sample is invalid.
    """
    n = _features(n)
    normalized = _samples(samples, n)
    space: list[tuple[bool, ...]] = []
    for index in range(hypothesis_count(n)):
        table = truth_table(index, n)
        if consistent_with(table, normalized):
            space.append(table)
    return tuple(space)


def predictions_at(
    hypotheses: Sequence[Sequence[bool]],
    inputs: Sequence[bool],
) -> tuple[bool, ...]:
    """Return the distinct predictions of ``hypotheses`` on ``inputs``.

    A result with two entries means the surviving hypotheses disagree, so the
    data do not determine the output.

    Raises:
        ValueError: If the inputs are empty or a table does not match them.
    """
    if not inputs:
        raise ValueError("inputs must not be empty")
    if not hypotheses:
        return ()
    values = {predict(table, inputs) for table in hypotheses}
    return tuple(sorted(values))


def unanimous_prediction(
    hypotheses: Sequence[Sequence[bool]],
    inputs: Sequence[bool],
) -> bool | None:
    """Return the shared prediction, or ``None`` if the hypotheses disagree.

    An empty version space also returns ``None``: there is no surviving
    hypothesis to predict with.

    Raises:
        ValueError: If the inputs are empty or a table does not match them.
    """
    values = predictions_at(hypotheses, inputs)
    if len(values) == 1:
        return values[0]
    return None


# Finite-class generalization ------------------------------------------------


def agreement_probability(error: float, samples: int) -> float:
    """Return the probability that a hypothesis with ``error`` fits all samples.

    Under independent sampling, a hypothesis that is wrong with probability
    ``error`` agrees with all ``samples`` examples with probability
    ``(1 - error) ** samples``.

    Raises:
        ValueError: If ``error`` is outside ``[0, 1]`` or ``samples`` is
            negative or not an integer.
    """
    error = _probability(error, "error")
    samples = _index(samples, 0, "samples")
    return (1.0 - error) ** samples


def union_bound(hypothesis_count: int, error: float, samples: int) -> float:
    """Return the union bound on seeing any consistent hypothesis with ``error``.

    For a finite class of size ``H``, the probability that some member with
    true error ``error`` fits all ``samples`` examples is at most

        min(1, H * (1 - error) ** samples).

    Raises:
        ValueError: If a size or probability is invalid.
    """
    count = _index(hypothesis_count, 1, "hypothesis_count")
    error = _probability(error, "error")
    samples = _index(samples, 0, "samples")
    return min(1.0, count * (1.0 - error) ** samples)


def generalization_bound(hypothesis_count: int, samples: int, delta: float) -> float:
    """Return the finite-class error bound at confidence ``1 - delta``.

    Using ``(1 - error) ** samples <= exp(-error * samples)`` and the union
    bound, choosing

        error = (log H + log(1 / delta)) / samples

    makes the failure probability at most ``delta``. The result is capped at
    ``1``; a cap means the bound is vacuous at this sample size.

    Assumptions: independent samples, a finite hypothesis class, and at least
    one consistent hypothesis (the realizable case). These are the standard
    conditions for the bound, not conclusions of this module.

    Raises:
        ValueError: If a size or probability is invalid.
    """
    count = _index(hypothesis_count, 1, "hypothesis_count")
    samples = _index(samples, 1, "samples")
    delta = _open_probability(delta, "delta")
    bound = (math.log(count) + math.log(1.0 / delta)) / samples
    return min(1.0, bound)


def sample_complexity(hypothesis_count: int, epsilon: float, delta: float) -> int:
    """Return the samples needed for error at most ``epsilon``.

    This is the smallest integer ``m`` with

        (log H + log(1 / delta)) / m <= epsilon.

    Assumptions are those of :func:`generalization_bound`.

    Raises:
        ValueError: If a size or probability is invalid.
    """
    count = _index(hypothesis_count, 1, "hypothesis_count")
    epsilon = _open_probability(epsilon, "epsilon")
    delta = _open_probability(delta, "delta")
    return math.ceil((math.log(count) + math.log(1.0 / delta)) / epsilon)


# Halving --------------------------------------------------------------------


def _table(table: Sequence[bool], n: int) -> tuple[bool, ...]:
    """Return ``table`` after checking it is a truth table on ``n`` features."""
    n = _features(n)
    try:
        values = tuple(table)
    except TypeError:
        raise ValueError("table must be a sequence") from None
    if len(values) != 1 << n:
        raise ValueError(f"table must have {1 << n} entries")
    if any(not isinstance(value, bool) for value in values):
        raise ValueError("table entries must be booleans")
    return values


def _query(query: Sequence[bool], n: int) -> tuple[bool, ...]:
    """Return ``query`` after checking it is an input on ``n`` features."""
    try:
        inputs = tuple(query)
    except TypeError:
        raise ValueError("each query must be a sequence") from None
    if len(inputs) != n:
        raise ValueError(f"each query must have {n} inputs")
    if any(not isinstance(value, bool) for value in inputs):
        raise ValueError("query entries must be booleans")
    return inputs


def identification_samples(n: int) -> int:
    """Return the number of labeled examples that pin a truth table: ``2**n``.

    The inputs on ``n`` features are the functions ``Fin n → Bool``, and there
    are ``2**n`` of them. Revealing the label of every input fixes the table.

    Raises:
        ValueError: If ``n`` is outside ``1..MAX_FEATURES``.
    """
    n = _features(n)
    return 1 << n


def remaining_hypotheses(n: int, revealed: int) -> int:
    """Return the tables consistent with ``revealed`` distinct labeled inputs.

    Each distinct revealed input removes half of the surviving class, so the
    count is ``2 ** (2**n - revealed)``. At ``revealed = 2**n`` it is 1.

    Raises:
        ValueError: If ``n`` is invalid or ``revealed`` is outside
            ``0..2**n``.
    """
    n = _features(n)
    revealed = _index(revealed, 0, "revealed")
    total = 1 << n
    if revealed > total:
        raise ValueError(f"revealed must be at most {total}, got {revealed}")
    return int(2 ** (total - revealed))


def reachable_state_count(n: int) -> int:
    """Return the number of reachable version spaces: ``3 ** (2**n)``.

    Each input is either unrevealed, revealed as ``False``, or revealed as
    ``True``. A partial labeling determines a unique consistent version space,
    and every partial labeling extends to a full table, so there are
    ``3 ** (2**n)`` reachable spaces.

    Raises:
        ValueError: If ``n`` is outside ``1..MAX_FEATURES``.
    """
    n = _features(n)
    return int(3 ** (1 << n))


def majority_prediction(
    hypotheses: Sequence[Sequence[bool]],
    inputs: Sequence[bool],
) -> bool | None:
    """Return the majority label of ``hypotheses`` on ``inputs``.

    An empty space or an exact tie returns ``None``; the tie is left to the
    caller rather than broken silently.

    Raises:
        ValueError: If the inputs are empty or a table does not match them.
    """
    if not inputs:
        raise ValueError("inputs must not be empty")
    if not hypotheses:
        return None
    true_count = sum(1 for table in hypotheses if predict(table, inputs))
    false_count = len(hypotheses) - true_count
    if true_count > false_count:
        return True
    if false_count > true_count:
        return False
    return None


def filter_space(
    space: Sequence[Sequence[bool]],
    inputs: Sequence[bool],
    label: bool,
) -> tuple[tuple[bool, ...], ...]:
    """Return the hypotheses in ``space`` that predict ``label`` on ``inputs``.

    This is the learner's state update: it narrows a version space by one
    revealed label.

    Raises:
        ValueError: If ``inputs`` is empty or non-Boolean, or ``label`` is not
            a boolean.
    """
    if not inputs:
        raise ValueError("inputs must not be empty")
    try:
        inputs = tuple(inputs)
    except TypeError:
        raise ValueError("inputs must be a sequence") from None
    if any(not isinstance(value, bool) for value in inputs):
        raise ValueError("inputs entries must be booleans")
    if not isinstance(label, bool):
        raise ValueError("label must be a boolean")
    return tuple(tuple(table) for table in space if predict(table, inputs) == label)


def halving_mistake_bound(n: int) -> int:
    """Return the halving mistake bound ``2**n`` for ``n`` features.

    The truth-table class has ``2 ** (2 ** n)`` members, so halving can be
    wrong at most ``log2`` of that many times, which is ``2**n``.

    Raises:
        ValueError: If ``n`` is outside ``1..MAX_FEATURES``.
    """
    n = _features(n)
    return 1 << n


@dataclass(frozen=True)
class HalvingRun:
    """The trace of one deterministic halving run.

    Attributes:
        predictions: The label predicted at each query.
        mistakes: How many predictions were wrong.
        version_space: The hypotheses consistent with every revealed label.
    """

    predictions: tuple[bool, ...]
    mistakes: int
    version_space: tuple[tuple[bool, ...], ...]

    @property
    def identified(self) -> bool:
        """Return whether exactly one hypothesis survives."""
        return len(self.version_space) == 1


def halving_run(
    n: int,
    target: tuple[bool, ...],
    queries: Sequence[Sequence[bool]],
) -> HalvingRun:
    """Run the halving algorithm against a fixed ``target`` table.

    At each query the learner predicts the majority label of the current
    version space, breaking a tie as ``False``. A wrong guess eliminates every
    hypothesis that agreed with it, which removes at least half of the space.
    Because the class has ``2 ** (2 ** n)`` members, at most ``2**n`` mistakes
    occur. The target is never eliminated: it agrees with every revealed label.

    Raises:
        ValueError: If ``n``, the target table, or a query is invalid.
    """
    n = _features(n)
    target = _table(target, n)
    space = version_space(n, ())
    predictions: list[bool] = []
    mistakes = 0
    for query in queries:
        inputs = _query(query, n)
        majority = majority_prediction(space, inputs)
        guess = False if majority is None else majority
        predictions.append(guess)
        actual = predict(target, inputs)
        if guess != actual:
            mistakes += 1
            space = filter_space(space, inputs, actual)
    return HalvingRun(tuple(predictions), mistakes, space)


@dataclass(frozen=True)
class AdversaryRun:
    """The trace of an adversary against the halving learner.

    Attributes:
        predictions: The learner's majority label at each query.
        mistakes: How many revealed labels differed from the prediction.
        version_space: The hypotheses consistent with every revealed label.
        target: The full table built from the adversary's answers, with
            unrevealed inputs set to ``False``.
    """

    predictions: tuple[bool, ...]
    mistakes: int
    version_space: tuple[tuple[bool, ...], ...]
    target: tuple[bool, ...]

    @property
    def identified(self) -> bool:
        """Return whether exactly one hypothesis survives."""
        return len(self.version_space) == 1


def adversary_run(
    n: int,
    queries: Sequence[Sequence[bool]],
) -> AdversaryRun:
    """Run a consistent adversary against the halving learner.

    On a fresh input the adversary reveals the opposite of the learner's
    majority guess; a partial labeling always extends to a full truth table, so
    the answer is consistent. On a repeated input it reveals the earlier answer.
    With all ``2**n`` inputs queried the adversary forces ``2**n`` mistakes and
    leaves a single surviving table.

    Raises:
        ValueError: If ``n`` or a query is invalid.
    """
    n = _features(n)
    space = version_space(n, ())
    answers: dict[tuple[bool, ...], bool] = {}
    predictions: list[bool] = []
    mistakes = 0
    for query in queries:
        inputs = _query(query, n)
        majority = majority_prediction(space, inputs)
        guess = False if majority is None else majority
        predictions.append(guess)
        if inputs in answers:
            label = answers[inputs]
        else:
            label = not guess
            answers[inputs] = label
        if guess != label:
            mistakes += 1
        space = filter_space(space, inputs, label)

    size = 1 << n
    target: list[bool] = []
    for row in range(size):
        inputs = tuple(bool((row >> position) & 1) for position in range(n))
        target.append(answers.get(inputs, False))
    return AdversaryRun(tuple(predictions), mistakes, space, tuple(target))


# Finite concept classes -----------------------------------------------------

Concept = tuple[bool, ...]


def _concept(concept: object, n: int) -> Concept:
    """Return ``concept`` after checking it is a truth table on ``n`` features."""
    if not isinstance(concept, tuple) or len(concept) != 1 << n:
        raise ValueError("concept must be a truth table on n features")
    if any(not isinstance(label, bool) for label in concept):
        raise ValueError("concept labels must be booleans")
    return cast(Concept, concept)


def _concept_class(concepts: Sequence[Concept], n: int) -> tuple[Concept, ...]:
    """Return a validated nonempty concept class on ``n`` features."""
    n = _features(n)
    if isinstance(concepts, (str, bytes)) or not isinstance(concepts, Sequence):
        raise ValueError("concepts must be a sequence of truth tables")
    class_tuple = tuple(concepts)
    if not class_tuple:
        raise ValueError("concepts must not be empty")
    return tuple(_concept(concept, n) for concept in class_tuple)


def _input_set(inputs: Sequence[Sequence[bool]], n: int) -> tuple[tuple[bool, ...], ...]:
    """Return validated distinct Boolean inputs of length ``n``."""
    if isinstance(inputs, (str, bytes)) or not isinstance(inputs, Sequence):
        raise ValueError("inputs must be a sequence of Boolean tuples")
    rows: list[tuple[bool, ...]] = []
    seen: set[tuple[bool, ...]] = set()
    for row in inputs:
        try:
            item = tuple(row)
        except TypeError:
            raise ValueError("each input must be a Boolean tuple") from None
        if len(item) != n:
            raise ValueError(f"each input must have {n} entries")
        if any(not isinstance(value, bool) for value in item):
            raise ValueError("input entries must be booleans")
        if item in seen:
            raise ValueError("inputs must be distinct")
        seen.add(item)
        rows.append(item)
    return tuple(rows)


def all_inputs(n: int) -> tuple[tuple[bool, ...], ...]:
    """Return every Boolean input on ``n`` features in product order.

    Raises:
        ValueError: If ``n`` is outside ``1..MAX_FEATURES``.
    """
    n = _features(n)
    return tuple(tuple(row) for row in itertools.product((False, True), repeat=n))


def restriction(
    concept: Concept,
    n: int,
    inputs: Sequence[Sequence[bool]],
) -> tuple[bool, ...]:
    """Return the labels ``concept`` assigns to ``inputs``, in order.

    Raises:
        ValueError: If the concept, ``n``, or the inputs are invalid.
    """
    n = _features(n)
    concept = _concept(concept, n)
    rows = _input_set(inputs, n)
    return tuple(predict(concept, row) for row in rows)


def _growth(concepts: Sequence[Concept], rows: Sequence[Sequence[bool]]) -> int:
    """Return the number of distinct labelings of ``rows``."""
    return len({tuple(predict(concept, row) for row in rows) for concept in concepts})


def growth_function(
    concepts: Sequence[Concept],
    n: int,
    inputs: Sequence[Sequence[bool]],
) -> int:
    """Return the number of distinct restrictions of ``concepts`` to ``inputs``.

    Raises:
        ValueError: If the class, ``n``, or the inputs are invalid.
    """
    n = _features(n)
    class_tuple = _concept_class(concepts, n)
    rows = _input_set(inputs, n)
    return _growth(class_tuple, rows)


def shatters(
    concepts: Sequence[Concept],
    n: int,
    inputs: Sequence[Sequence[bool]],
) -> bool:
    """Return whether ``concepts`` realizes every labeling of ``inputs``.

    Raises:
        ValueError: If the class, ``n``, or the inputs are invalid.
    """
    n = _features(n)
    class_tuple = _concept_class(concepts, n)
    rows = _input_set(inputs, n)
    return _growth(class_tuple, rows) == 1 << len(rows)


def vc_dimension(concepts: Sequence[Concept], n: int) -> int:
    """Return the size of the largest input set shattered by ``concepts``.

    The search is finite: it checks input subsets from smallest to largest and
    stops at the first size that is not shattered. Shattering is downward
    closed, so no larger set can be shattered once a size fails. The cost grows
    with the class size and, at the failing size, with the number of subsets.

    Raises:
        ValueError: If the class or ``n`` is invalid.
    """
    n = _features(n)
    class_tuple = _concept_class(concepts, n)
    inputs = all_inputs(n)
    best = 0
    for size in range(1, len(inputs) + 1):
        found = any(
            _growth(class_tuple, subset) == 1 << size
            for subset in itertools.combinations(inputs, size)
        )
        if not found:
            break
        best = size
    return best


def vc_dimension_full(n: int) -> int:
    """Return the VC dimension of the full truth-table class on ``n`` features.

    The full class realizes every labeling of every input set, and there are
    ``2**n`` inputs, so the dimension is ``2**n``.

    Raises:
        ValueError: If ``n`` is outside ``1..MAX_FEATURES``.
    """
    n = _features(n)
    return 1 << n


def sauer_shelah_bound(m: int, d: int) -> int:
    """Return ``sum_{i=0}^{min(d, m)} C(m, i)``.

    This is the Sauer-Shelah bound on the number of distinct restrictions of a
    class with VC dimension ``d`` to ``m`` inputs.

    Raises:
        ValueError: If ``m`` or ``d`` is not a nonnegative integer.
    """
    m = _index(m, 0, "m")
    d = _index(d, 0, "d")
    return sum(math.comb(m, i) for i in range(min(d, m) + 1))


# Finite proof search --------------------------------------------------------


def prop_variable(name: str) -> Formula:
    """Return the propositional variable ``name``.

    Raises:
        ValueError: If ``name`` is not a string.
    """
    if not isinstance(name, str) or not name:
        raise ValueError("name must be a non-empty string")
    return ("var", name)


def prop_implication(left: Formula, right: Formula) -> Formula:
    """Return the implication ``left -> right``.

    Raises:
        ValueError: If either argument is not a formula.
    """
    left = _require_formula(left, "left")
    right = _require_formula(right, "right")
    return ("impl", left, right)


def is_formula(value: object) -> TypeGuard[Formula]:
    """Return whether ``value`` is a propositional formula."""
    if not isinstance(value, tuple) or not value:
        return False
    tag = value[0]
    if tag == "var":
        return len(value) == 2 and isinstance(value[1], str) and bool(value[1])
    if tag == "impl":
        return len(value) == 3 and is_formula(value[1]) and is_formula(value[2])
    return False


def _require_formula(value: object, name: str) -> Formula:
    """Return ``value`` after checking that it is a formula."""
    if not is_formula(value):
        raise ValueError(f"{name} must be a propositional formula")
    return value


def modus_ponens(left: Formula, right: Formula, conclusion: Formula) -> bool:
    """Return whether ``conclusion`` follows from ``left`` and ``right`` by MP."""
    return (
        len(right) == 3 and right[0] == "impl" and right[1] == left and right[2] == conclusion
    ) or (len(left) == 3 and left[0] == "impl" and left[1] == right and left[2] == conclusion)


def _implication_parts(formula: Formula) -> tuple[Formula, Formula] | None:
    """Return ``(antecedent, conclusion)`` for an implication, else ``None``."""
    if len(formula) == 3 and formula[0] == "impl":
        return cast(Formula, formula[1]), cast(Formula, formula[2])
    return None


def subformulas(formula: Formula) -> frozenset[Formula]:
    """Return every subformula of ``formula``, including ``formula`` itself.

    Raises:
        ValueError: If ``formula`` is not a propositional formula.
    """
    formula = _require_formula(formula, "formula")
    found: set[Formula] = set()
    stack: list[Formula] = [formula]
    while stack:
        current = stack.pop()
        if current in found:
            continue
        found.add(current)
        parts = _implication_parts(current)
        if parts is not None:
            stack.append(parts[0])
            stack.append(parts[1])
    return frozenset(found)


def formula_universe(basis: Sequence[Formula]) -> frozenset[Formula]:
    """Return every subformula of every formula in ``basis``.

    Modus ponens never creates a formula outside this finite set, so it bounds
    the closure and any derivation.

    Raises:
        ValueError: If a basis entry is not a formula.
    """
    universe: set[Formula] = set()
    for formula in basis:
        universe.update(subformulas(_require_formula(formula, "basis entry")))
    return frozenset(universe)


def closure(basis: Sequence[Formula]) -> frozenset[Formula]:
    """Return the least set containing ``basis`` and closed under modus ponens.

    The iteration is monotone on a finite universe, so it terminates. Every
    conclusion is a subformula of a known implication, hence a member of
    :func:`formula_universe`.

    Raises:
        ValueError: If a basis entry is not a formula.
    """
    known: set[Formula] = set()
    for formula in basis:
        known.add(_require_formula(formula, "basis entry"))
    while True:
        added: set[Formula] = set()
        for formula in known:
            parts = _implication_parts(formula)
            if parts is not None and parts[0] in known:
                added.add(parts[1])
        if added.issubset(known):
            break
        known |= added
    return frozenset(known)


def modus_ponens_step(known: Iterable[Formula]) -> frozenset[Formula]:
    """Return ``known`` plus every immediate modus-ponens conclusion.

    This is one round of forward chaining. It is the finite operator whose
    least fixed point :func:`closure` computes.

    Raises:
        ValueError: If an entry is not a formula.
    """
    known_set: set[Formula] = set()
    for formula in known:
        known_set.add(_require_formula(formula, "formula"))
    added = set(known_set)
    for formula in known_set:
        parts = _implication_parts(formula)
        if parts is not None and parts[0] in known_set:
            added.add(parts[1])
    return frozenset(added)


def closure_iterates(basis: Sequence[Formula], steps: int) -> frozenset[Formula]:
    """Return ``steps`` rounds of forward chaining applied to ``basis``.

    ``closure_iterates(basis, 0)`` is the basis, and each further round is one
    application of :func:`modus_ponens_step`. The result is exactly the
    ``steps``-th finite iterate whose union is :func:`closure`.

    Raises:
        ValueError: If a basis entry or ``steps`` is invalid.
    """
    steps = _index(steps, 0, "steps")
    known = frozenset(_require_formula(formula, "basis entry") for formula in basis)
    for _ in range(steps):
        known = modus_ponens_step(known)
    return known


def closure_depth(basis: Sequence[Formula]) -> int:
    """Return the number of rounds until forward chaining reaches a fixed point.

    The returned ``k`` is the least number with
    ``closure_iterates(basis, k) == closure_iterates(basis, k + 1)``. Because
    every round stays inside the finite subformula universe, the loop
    terminates.

    Raises:
        ValueError: If a basis entry is not a formula.
    """
    known = closure_iterates(basis, 0)
    depth = 0
    while True:
        advanced = modus_ponens_step(known)
        if advanced == known:
            return depth
        known = advanced
        depth += 1


def is_closed(formulas: Sequence[Formula]) -> bool:
    """Return whether ``formulas`` is closed under modus ponens.

    Raises:
        ValueError: If an entry is not a formula.
    """
    known: set[Formula] = set()
    for formula in formulas:
        known.add(_require_formula(formula, "formula"))
    for formula in known:
        parts = _implication_parts(formula)
        if parts is not None and parts[0] in known and parts[1] not in known:
            return False
    return True


def check_derivation(basis: Sequence[Formula], steps: Sequence[Formula]) -> bool:
    """Return whether every step is a premise or follows by modus ponens.

    ``basis`` is the set of assumed formulas. ``steps`` is the ordered proof.
    Each step must be a member of ``basis`` or follow by modus ponens from two
    earlier steps.

    Raises:
        ValueError: If a basis entry or step is not a formula.
    """
    premises: set[Formula] = set()
    for formula in basis:
        premises.add(_require_formula(formula, "basis entry"))
    lines: list[Formula] = []
    for step in steps:
        step = _require_formula(step, "step")
        if step not in premises:
            justified = any(
                modus_ponens(lines[i], lines[j], step)
                for i in range(len(lines))
                for j in range(len(lines))
            )
            if not justified:
                return False
        lines.append(step)
    return True


@dataclass(frozen=True)
class Derivation:
    """A checked finite derivation of ``target`` from ``basis``.

    Attributes:
        basis: Assumed formulas.
        steps: Ordered proof lines.
        target: The formula being derived.
    """

    basis: tuple[Formula, ...]
    steps: tuple[Formula, ...]
    target: Formula

    def __post_init__(self) -> None:
        if not isinstance(self.basis, tuple) or not isinstance(self.steps, tuple):
            raise ValueError("basis and steps must be tuples")
        if not check_derivation(self.basis, self.steps):
            raise ValueError("steps do not form a valid derivation")
        if self.target not in self.steps:
            raise ValueError("target must appear in the derivation")


def derive(
    basis: Sequence[Formula],
    target: Formula,
    max_steps: int = 64,
) -> Derivation | None:
    """Search for a bounded modus-ponens derivation of ``target``.

    The search is a finite forward-chaining agent. It returns a checked
    :class:`Derivation`, or ``None`` if the target is not reached within
    ``max_steps`` lines. A returned derivation is verified by construction.

    Args:
        basis: Assumed formulas.
        target: Formula to derive.
        max_steps: Maximum number of proof lines, including the basis.

    Raises:
        ValueError: If the basis or target is invalid, or ``max_steps`` is
            not a positive integer.
    """
    basis_tuple = tuple(basis)
    if not basis_tuple:
        raise ValueError("basis must not be empty")
    for formula in basis_tuple:
        _require_formula(formula, "basis entry")
    target = _require_formula(target, "target")
    max_steps = _index(max_steps, 1, "max_steps")

    lines = list(basis_tuple)
    known = set(basis_tuple)
    if target in known:
        return Derivation(basis_tuple, tuple(lines), target)

    while len(lines) < max_steps:
        added = False
        for i in range(len(lines)):
            for j in range(len(lines)):
                right = lines[j]
                if len(right) == 3 and right[0] == "impl" and right[1] == lines[i]:
                    conclusion = _require_formula(right[2], "conclusion")
                    if conclusion not in known:
                        lines.append(conclusion)
                        known.add(conclusion)
                        added = True
                        if conclusion == target:
                            return Derivation(basis_tuple, tuple(lines), target)
        if not added:
            break
    return None


# Finite proof semantics -----------------------------------------------------


def formula_variables(formula: Formula) -> tuple[str, ...]:
    """Return the distinct variable names of ``formula`` in sorted order.

    Raises:
        ValueError: If ``formula`` is not a propositional formula.
    """
    formula = _require_formula(formula, "formula")
    names: set[str] = set()
    stack: list[Formula] = [formula]
    while stack:
        current = stack.pop()
        if current[0] == "var":
            names.add(cast(str, current[1]))
        else:
            stack.append(cast(Formula, current[1]))
            stack.append(cast(Formula, current[2]))
    return tuple(sorted(names))


def _evaluate(formula: Formula, assignment: Mapping[str, bool]) -> bool:
    """Evaluate a formula under a total Boolean assignment."""
    if formula[0] == "var":
        name = cast(str, formula[1])
        if name not in assignment:
            raise ValueError(f"assignment is missing variable {name!r}")
        value = assignment[name]
        if not isinstance(value, bool):
            raise ValueError(f"assignment value for {name!r} must be a boolean")
        return value
    return (not _evaluate(cast(Formula, formula[1]), assignment)) or _evaluate(
        cast(Formula, formula[2]), assignment
    )


def evaluate(formula: Formula, assignment: Mapping[str, bool]) -> bool:
    """Return the truth value of ``formula`` under ``assignment``.

    The assignment must give a Boolean value for every variable that occurs in
    the formula; extra keys are ignored.

    Raises:
        ValueError: If the formula is invalid, the assignment is not a mapping,
            a needed variable is missing, or a needed value is not Boolean.
    """
    formula = _require_formula(formula, "formula")
    if not isinstance(assignment, Mapping):
        raise ValueError("assignment must be a mapping")
    return _evaluate(formula, assignment)


def entails(basis: Sequence[Formula], target: Formula) -> bool:
    """Return whether every model of ``basis`` is a model of ``target``.

    This is finite truth-table entailment. The variables are the union of those
    in the basis and the target; every Boolean assignment to them is checked.

    Raises:
        ValueError: If a formula is invalid, or the union has more than
            ``MAX_ENTAILMENT_VARIABLES`` variables.
    """
    basis = tuple(_require_formula(formula, "basis entry") for formula in basis)
    target = _require_formula(target, "target")
    variables: set[str] = set(formula_variables(target))
    for formula in basis:
        variables.update(formula_variables(formula))
    names = tuple(sorted(variables))
    if len(names) > MAX_ENTAILMENT_VARIABLES:
        raise ValueError(
            f"entailment needs at most {MAX_ENTAILMENT_VARIABLES} variables, " f"got {len(names)}"
        )
    for values in itertools.product((False, True), repeat=len(names)):
        assignment = dict(zip(names, values, strict=True))
        if all(evaluate(formula, assignment) for formula in basis) and not evaluate(
            target, assignment
        ):
            return False
    return True


def is_tautology(formula: Formula) -> bool:
    """Return whether ``formula`` is true under every assignment.

    Raises:
        ValueError: If ``formula`` is invalid or has too many variables.
    """
    return entails((), formula)


# Finite game planning ------------------------------------------------------

Game = int | tuple[str, tuple["Game", ...]]

MAX_GAME_DEPTH = 12
MAX_STRATEGY_PAIRS = 100_000

Path = tuple[int, ...]


def game_leaf(payoff: int) -> Game:
    """Return a terminal game with the integer ``payoff`` for Max.

    Raises:
        ValueError: If ``payoff`` is not an integer.
    """
    if isinstance(payoff, bool) or not isinstance(payoff, int):
        raise ValueError("payoff must be an integer")
    return payoff


def _game_node(tag: str, children: Sequence[Game]) -> Game:
    """Return the node ``tag`` with nonempty ``children``.

    Raises:
        ValueError: If ``children`` is not a nonempty sequence of games.
    """
    if not isinstance(children, Sequence) or isinstance(children, (str, bytes)):
        raise ValueError("children must be a sequence of games")
    kids = tuple(children)
    if not kids:
        raise ValueError("a game node must have at least one child")
    for child in kids:
        _require_game(child, "child")
    return (tag, kids)


def max_node(children: Sequence[Game]) -> Game:
    """Return a node at which Max chooses one child.

    Raises:
        ValueError: If ``children`` is not a nonempty sequence of games.
    """
    return _game_node("max", children)


def min_node(children: Sequence[Game]) -> Game:
    """Return a node at which Min chooses one child.

    Raises:
        ValueError: If ``children`` is not a nonempty sequence of games.
    """
    return _game_node("min", children)


def is_game(value: object) -> TypeGuard[Game]:
    """Return whether ``value`` is a finite game tree."""
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return True
    if not isinstance(value, tuple) or len(value) != 2:
        return False
    tag, children = value
    if tag not in ("max", "min"):
        return False
    if not isinstance(children, tuple) or not children:
        return False
    return all(is_game(child) for child in children)


def _require_game(value: object, name: str) -> Game:
    """Return ``value`` after checking that it is a finite game tree."""
    if not is_game(value):
        raise ValueError(f"{name} must be a finite game tree")
    return value


def minimax(game: Game) -> int:
    """Return the backward-induction value of ``game``.

    Max nodes take the largest child value and Min nodes the smallest, so the
    computation is structural recursion on a finite tree.

    Raises:
        ValueError: If ``game`` is not a finite game tree.
    """
    game = _require_game(game, "game")
    if isinstance(game, int):
        return game
    tag, children = game
    values = [minimax(child) for child in children]
    return max(values) if tag == "max" else min(values)


def optimal_move(game: Game) -> int | None:
    """Return the first child index that attains :func:`minimax`.

    ``None`` is returned at a leaf, where there is no move to make. Ties are
    broken by the smallest index.

    Raises:
        ValueError: If ``game`` is not a finite game tree.
    """
    game = _require_game(game, "game")
    if isinstance(game, int):
        return None
    tag, children = game
    values = [minimax(child) for child in children]
    best = max(values) if tag == "max" else min(values)
    return values.index(best)


def leaf_payoffs(game: Game) -> tuple[int, ...]:
    """Return the payoffs of the leaves in left-to-right order.

    Raises:
        ValueError: If ``game`` is not a finite game tree.
    """
    game = _require_game(game, "game")
    if isinstance(game, int):
        return (game,)
    _, children = game
    payoffs: list[int] = []
    for child in children:
        payoffs.extend(leaf_payoffs(child))
    return tuple(payoffs)


def game_depth(game: Game) -> int:
    """Return the number of edges on the longest root-to-leaf path.

    Raises:
        ValueError: If ``game`` is not a finite game tree.
    """
    game = _require_game(game, "game")
    if isinstance(game, int):
        return 0
    _, children = game
    return 1 + max(game_depth(child) for child in children)


def game_node_count(game: Game) -> int:
    """Return the number of nodes, counting leaves.

    Raises:
        ValueError: If ``game`` is not a finite game tree.
    """
    game = _require_game(game, "game")
    if isinstance(game, int):
        return 1
    _, children = game
    return 1 + sum(game_node_count(child) for child in children)


def game_leaf_count(game: Game) -> int:
    """Return the number of leaves.

    Raises:
        ValueError: If ``game`` is not a finite game tree.
    """
    game = _require_game(game, "game")
    if isinstance(game, int):
        return 1
    _, children = game
    return sum(game_leaf_count(child) for child in children)


def max_strategy_count(game: Game) -> int:
    """Return the number of pure strategies for Max.

    A strategy chooses one child at every Max node, so the count is the product
    of the branching factors of those nodes.

    Raises:
        ValueError: If ``game`` is not a finite game tree.
    """
    game = _require_game(game, "game")
    if isinstance(game, int):
        return 1
    tag, children = game
    product = 1
    for child in children:
        product *= max_strategy_count(child)
    if tag == "max":
        product *= len(children)
    return product


def min_strategy_count(game: Game) -> int:
    """Return the number of pure strategies for Min.

    Raises:
        ValueError: If ``game`` is not a finite game tree.
    """
    game = _require_game(game, "game")
    if isinstance(game, int):
        return 1
    tag, children = game
    product = 1
    for child in children:
        product *= min_strategy_count(child)
    if tag == "min":
        product *= len(children)
    return product


def _decision_nodes(game: Game, tag: str, path: Path = ()) -> list[tuple[Path, int]]:
    """Return ``(path, width)`` for every node of ``tag`` in preorder."""
    if isinstance(game, int):
        return []
    node_tag, children = game
    found: list[tuple[Path, int]] = []
    if node_tag == tag:
        found.append((path, len(children)))
    for index, child in enumerate(children):
        found.extend(_decision_nodes(child, tag, path + (index,)))
    return found


def _strategies(nodes: Sequence[tuple[Path, int]]) -> tuple[dict[Path, int], ...]:
    """Return every move table over ``nodes``."""
    if not nodes:
        return ({},)
    (path, width), rest = nodes[0], tuple(nodes[1:])
    tails = _strategies(rest)
    return tuple({path: choice, **tail} for choice in range(width) for tail in tails)


def _play(game: Game, max_moves: dict[Path, int], min_moves: dict[Path, int]) -> int:
    """Return the payoff reached when both strategies are followed."""
    path: Path = ()
    while not isinstance(game, int):
        _, children = game
        moves = max_moves if path in max_moves else min_moves
        index = moves[path]
        game = children[index]
        path += (index,)
    return game


def strategy_value(game: Game) -> int:
    """Return ``max`` over Max strategies of ``min`` over Min strategies.

    This is a brute-force cross-check of :func:`minimax` on small trees: it
    enumerates every pure strategy pair and resolves the play. The standard
    perfect-information theorem says the two values agree; the tests check that
    on finite examples rather than proving the theorem here.

    Raises:
        ValueError: If ``game`` is not a finite game tree, or the strategy
            product exceeds ``MAX_STRATEGY_PAIRS``.
    """
    game = _require_game(game, "game")
    pairs = max_strategy_count(game) * min_strategy_count(game)
    if pairs > MAX_STRATEGY_PAIRS:
        raise ValueError(
            f"strategy enumeration needs {pairs} pairs, " f"above the limit of {MAX_STRATEGY_PAIRS}"
        )
    min_strategies = _strategies(_decision_nodes(game, "min"))
    return max(
        min(_play(game, max_moves, min_moves) for min_moves in min_strategies)
        for max_moves in _strategies(_decision_nodes(game, "max"))
    )


def full_binary_tree(depth: int, payoff: int = 0) -> Game:
    """Return a full binary tree of Max nodes with every leaf at ``payoff``.

    The tree has ``2 ** depth`` leaves and ``2 ** (depth + 1) - 1`` nodes.

    Raises:
        ValueError: If ``depth`` is not an integer in ``[0, MAX_GAME_DEPTH]``
            or ``payoff`` is not an integer.
    """
    depth = _index(depth, 0, "depth")
    if depth > MAX_GAME_DEPTH:
        raise ValueError(f"depth must be at most {MAX_GAME_DEPTH}, got {depth}")
    game = game_leaf(payoff)
    for _ in range(depth):
        game = max_node((game, game))
    return game


__all__ = [
    "AdversaryRun",
    "Concept",
    "Derivation",
    "FiniteAgent",
    "FiniteAutomaton",
    "Game",
    "HalvingRun",
    "Instruction",
    "MealyMachine",
    "MooreMachine",
    "accepted_words_of_length",
    "adversary_run",
    "agent_count",
    "agreement_probability",
    "all_inputs",
    "automaton_count",
    "check_derivation",
    "closure",
    "closure_depth",
    "closure_iterates",
    "complement_automaton",
    "consistent_with",
    "derivative_automaton",
    "derive",
    "difference_automata",
    "distinguishing_word",
    "distinguishing_word_between",
    "entails",
    "equivalent_automata",
    "evaluate",
    "filter_space",
    "formula_universe",
    "formula_variables",
    "full_binary_tree",
    "game_depth",
    "game_leaf",
    "game_leaf_count",
    "game_node_count",
    "generalization_bound",
    "growth_function",
    "halving_mistake_bound",
    "halving_run",
    "hypothesis_count",
    "identification_samples",
    "intersection_automata",
    "is_closed",
    "is_formula",
    "is_game",
    "is_minimal",
    "is_tautology",
    "learn_hypothesis",
    "leaf_payoffs",
    "majority_prediction",
    "max_node",
    "max_strategy_count",
    "mealy_count",
    "mealy_table_count",
    "min_node",
    "min_strategy_count",
    "minimax",
    "minimize_automaton",
    "modus_ponens",
    "modus_ponens_step",
    "moore_count",
    "moore_table_count",
    "nerode_state_count",
    "optimal_move",
    "predict",
    "predictions_at",
    "program_count",
    "prop_implication",
    "prop_variable",
    "reachable_state_count",
    "reachable_states",
    "remaining_hypotheses",
    "restriction",
    "run_program",
    "sample_complexity",
    "sauer_shelah_bound",
    "shatters",
    "strategy_value",
    "subformulas",
    "symmetric_difference_automata",
    "syntactic_monoid",
    "syntactic_monoid_size",
    "transition_count",
    "transition_monoid",
    "transition_monoid_size",
    "truth_table",
    "unanimous_prediction",
    "union_automata",
    "union_bound",
    "vc_dimension",
    "vc_dimension_full",
    "version_space",
]
