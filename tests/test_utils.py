from src.utils import to_number


def test_commas():
    assert to_number("1,518,570") == 1518570


def test_decimal():
    assert to_number("39385711.1") == 39385711.1


def test_blank_and_dash_are_missing():
    assert to_number("") is None
    assert to_number("-") is None


def test_zero_is_not_missing():
    assert to_number("0") == 0