import pytest

from primepower import Factorization, ONE, decode, encode, render, render_flat, to_dot


def test_round_trips_one_through_100():
    for n in range(1, 101):
        assert decode(encode(n)) == n


@pytest.mark.parametrize(
    ("n", "flat"),
    [(1, "1"), (2, "01"), (3, "001"), (4, "02"), (5, "0001"), (6, "011")],
)
def test_flat_column_semantics(n, flat):
    assert render_flat(encode(n)) == flat


@pytest.mark.parametrize(
    ("n", "recursive"),
    [(1, "1"), (2, "01"), (3, "001"), (4, "01(01)"), (8, "01(001)"),
     (9, "001(01)"), (16, "01(01(01))"), (30, "0111")],
)
def test_recursive_examples(n, recursive):
    assert render(encode(n)) == recursive


def test_structure_is_immutable_and_structurally_equal():
    assert encode(72) == Factorization((encode(3), encode(2)))
    assert hash(encode(72)) == hash(Factorization((encode(3), encode(2))))


def test_one_is_explicit():
    assert encode(1) is ONE
    assert decode(ONE) == 1


def test_invalid_domain():
    for value in (0, -1, True, 2.5):
        with pytest.raises(ValueError):
            encode(value)


def test_graph_renderer_keeps_prime_column_labels():
    graph = to_dot(encode(6))
    assert "p1=2" in graph
    assert "p2=3" in graph


def test_recursive_renderer_is_structurally_literal():
    assert render(encode(16)) == "01(01(01))"


def test_multidigit_flat_exponents_are_single_tokens():
    assert render_flat(encode(2**10)) == "0[10]"
    assert render_flat(encode((2**10) * 3)) == "0[10]1"
