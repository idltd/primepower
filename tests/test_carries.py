from primepower.analysis import RangeAnalysis
from primepower.counting import carry_spectrum


def test_target_factorization_is_prime_base_carry_spectrum():
    analysis = RangeAnalysis(100)
    spectrum = carry_spectrum(71, analysis)  # 72 = 2^3 * 3^2
    assert [(carry.base, carry.length) for carry in spectrum.carries] == [(2, 3), (3, 2)]
    assert spectrum.simultaneous_carry_count == 2
    assert spectrum.maximum_carry_length == 3


def test_prime_target_has_one_length_one_carry():
    analysis = RangeAnalysis(100)
    spectrum = carry_spectrum(96, analysis)
    assert [(carry.base, carry.length) for carry in spectrum.carries] == [(97, 1)]
