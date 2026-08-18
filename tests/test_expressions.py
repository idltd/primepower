from fractions import Fraction

from primepower import Add, Divide, IntegerLiteral, Multiply, make_dossier, render, successor_dossier


def test_construction_is_retained_after_normalization():
    expression = Multiply(IntegerLiteral(4), IntegerLiteral(4))
    dossier = make_dossier(expression)
    assert dossier.construction is expression
    assert dossier.evaluation.value == 16
    assert render(dossier.base_prime) == "01(01(01))"
    assert [step.rule for step in dossier.history] == ["evaluate-exact", "factor-and-recursively-encode"]


def test_different_histories_can_have_same_value():
    a = make_dossier(Multiply(IntegerLiteral(4), IntegerLiteral(4)))
    b = make_dossier(Add(IntegerLiteral(15), IntegerLiteral(1)))
    assert a.construction != b.construction
    assert a.evaluation.value == b.evaluation.value == 16
    assert a.base_prime == b.base_prime


def test_fraction_stays_exact_but_has_no_positive_integer_tree():
    dossier = make_dossier(Divide(IntegerLiteral(3), IntegerLiteral(2)))
    assert dossier.evaluation.value == Fraction(3, 2)
    assert dossier.base_prime is None


def test_division_by_zero_is_retained_and_not_cancelled():
    expression = Divide(IntegerLiteral(3), IntegerLiteral(0))
    dossier = make_dossier(expression)
    assert dossier.construction is expression
    assert dossier.evaluation.status == "undefined"
    assert dossier.base_prime is None
    assert dossier.history == ()
    multiplied = make_dossier(Multiply(expression, IntegerLiteral(0)))
    assert multiplied.evaluation.status == "undefined"


def test_successor_dossier_records_counting_operation():
    dossier = successor_dossier(15)
    assert dossier.evaluation.value == 16
    assert isinstance(dossier.construction, Add)
