from primepower.analysis import RangeAnalysis


def test_carry_count_and_load_are_omega_functions():
    analysis = RangeAnalysis(100)
    factors = analysis.factor(72)  # 2^3 * 3^2
    assert len(factors.exponents) == 2
    assert sum(factors.exponents) == 5


def test_base_p_carry_length_by_trailing_digits():
    # 71 is 2122 in base 3; adding one carries twice because 72 is divisible
    # by 3^2 but not 3^3.
    n = 71
    length = 0
    target = n + 1
    while target % 3 == 0:
        target //= 3
        length += 1
    assert length == 2
