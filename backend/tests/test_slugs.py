import pytest
from app.slugs import check_slug


@pytest.mark.parametrize('slug', ['abc', 'barbershop', 'my-shop-1', 'a1b', 'a' * 30])
def test_valid_slugs(slug):
    assert check_slug(slug) is None


@pytest.mark.parametrize('slug', [
    'ab',            # короче 3
    'a' * 31,        # длиннее 30
    '-barber',       # дефис в начале
    'barber-',       # дефис в конце
    'bar--ber',      # двойной дефис
    'Barber',        # заглавные (в схеме приводятся к нижнему регистру до проверки)
    'bar ber',       # пробел
    'bar_ber',       # подчёркивание
    'барбер',        # кириллица
    '',              # пусто
])
def test_invalid_slugs(slug):
    assert check_slug(slug) is not None


@pytest.mark.parametrize('slug', ['admin', 'api', 'login', 'dashboard'])
def test_reserved_slugs(slug):
    assert check_slug(slug) == 'Этот адрес зарезервирован'