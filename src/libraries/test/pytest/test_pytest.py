def add1(x: int) -> int:
    return x + 1


def test_1() -> None:
    assert add1(1) == 2


class TestClass:
    def test_one(self) -> None:
        x = "one"
        assert "o" in x

    def test_two(self) -> None:
        x = "two"
        assert "o" in x

    class TestNestedClass:
        def test_three(self) -> None:
            x = "three"
            assert "h" in x

        def test_four(self) -> None:
            x = "four"
            assert "o" in x


class TestFixture:
    def test_autouse_fixture(self) -> None:
        print("test_autouse_fixture")

    def test_fixture(self, func_fixture: str) -> None:
        print("func_fixture")
        print(func_fixture)
