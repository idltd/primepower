from primepower.analysis import RangeAnalysis


def test_small_metrics_and_heights():
    a = RangeAnalysis(100)
    assert a.height[1] == 0
    assert a.height[2] == 1
    assert a.height[4] == 2
    assert a.height[16] == 3
    assert a.prime_support[12] == 2
    assert a.prime_columns[5] == 3


def test_factorization_and_class_keys():
    a = RangeAnalysis(100)
    assert a.factor(72).primes == (2, 3)
    assert a.factor(72).exponents == (3, 2)
    assert a.exponent_signature(12) == a.exponent_signature(18) == (1, 2)
    assert a.tree_shape(6) == a.tree_shape(35)
    assert a.tree_shape_id[6] == a.tree_shape_id[35]
    assert a.tree_shape_id[4] == a.tree_shape_id[8]  # exponent labels ignored recursively


def test_recursive_text_lengths_match_renderer():
    from primepower import encode, render, render_flat

    a = RangeAnalysis(100)
    for n in range(1, 101):
        assert a.recursive_text_length[n] == len(render(encode(n)))
        assert a.flat_text_length[n] == len(render_flat(encode(n)))


def test_prime_and_perfect_power_detection():
    a = RangeAnalysis(100)
    assert a.is_prime(97)
    assert not a.is_prime(1)
    assert a.is_perfect_power(64)
    assert not a.is_perfect_power(12)
