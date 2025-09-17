from ui.utils import coerce_number


def test_coerce_number_int():
    assert coerce_number(5, default=0, to_type=int) == 5


def test_coerce_number_str_float():
    assert coerce_number("1,234.5", default=0, to_type=float) == 1234.5


def test_coerce_number_dict():
    assert coerce_number({'value': '42'}, default=0, to_type=int) == 42


def test_coerce_number_bad():
    assert coerce_number('not-a-number', default=7, to_type=int) == 7
