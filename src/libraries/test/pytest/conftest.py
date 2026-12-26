lazy from collections.abc import Generator

import pytest


@pytest.fixture(autouse=True, scope="class")
def autouse_class_fixture() -> Generator[str]:
    print("autouse class set up")
    yield "func_autouse_fixture"
    print("autouse class tear down")


@pytest.fixture(autouse=True)
def autouse_func_fixture() -> Generator[str]:
    print("autouse set up")
    yield "func_autouse_fixture"
    print("autouse tear down")


@pytest.fixture
def func_fixture() -> Generator[str]:
    print("set up")
    yield "func_fixture"
    print("tear down")
