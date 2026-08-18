from primepower.analysis import RangeAnalysis


def test_shape_catalog_is_recursive_and_stable():
    a = RangeAnalysis(100)
    assert a.tree_shape_catalog[0] == ()       # explicit One
    assert a.tree_shape_catalog[1] == (0,)     # primes
    assert a.tree_shape_catalog[a.tree_shape_id[6]] == (0, 0)


def test_consecutive_supports_are_disjoint():
    a = RangeAnalysis(100)
    for n in range(1, 100):
        assert set(a.factor(n).primes).isdisjoint(a.factor(n + 1).primes)
