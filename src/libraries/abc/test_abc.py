from abc import ABC, abstractmethod
from collections.abc import Iterable, Iterator, Sized

import pytest


class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

    @property
    @abstractmethod
    def name(self) -> str: ...

    def describe(self) -> str:
        return f"{self.name}: {self.area()}"


class Square(Shape):
    def __init__(self, side: float) -> None:
        self.side = side

    def area(self) -> float:
        return self.side**2

    @property
    def name(self) -> str:
        return "正方形"


class Test抽象クラス:
    def test_抽象クラスはインスタンス化できない(self) -> None:
        with pytest.raises(TypeError, match="Can't instantiate abstract class Shape"):
            Shape()  # type: ignore[abstract]

    def test_抽象メソッドを実装し忘れたサブクラスもインスタンス化できない(
        self,
    ) -> None:
        class NoArea(Shape):
            @property
            def name(self) -> str:
                return "面積なし"

        with pytest.raises(TypeError, match="abstract method 'area'"):
            NoArea()  # type: ignore[abstract]

    def test_抽象プロパティも実装しないとインスタンス化できない(self) -> None:
        class NoName(Shape):
            def area(self) -> float:
                return 0

        with pytest.raises(TypeError, match="abstract method 'name'"):
            NoName()  # type: ignore[abstract]

    def test_すべて実装したサブクラスはインスタンス化できる(self) -> None:
        assert Square(2).area() == 4

    def test_抽象クラスに書いた具象メソッドはサブクラスで使える(self) -> None:
        assert Square(2).describe() == "正方形: 4"

    def test_抽象メソッドの一覧は__abstractmethods__で分かる(self) -> None:
        assert Shape.__abstractmethods__ == frozenset({"area", "name"})


class Test仮想サブクラス:
    def test_registerすると継承していなくてもサブクラスとみなされる(self) -> None:
        class Circle:
            def area(self) -> float:
                return 3.14

        Shape.register(Circle)

        assert issubclass(Circle, Shape)
        assert isinstance(Circle(), Shape)

    def test_registerしたクラスは抽象メソッドの実装を確かめられない(self) -> None:
        class Empty:
            pass

        Shape.register(Empty)

        assert isinstance(Empty(), Shape)
        assert not hasattr(Empty(), "area")

    def test_registerしたクラスは抽象クラスのメソッドを受け継がない(self) -> None:
        class Triangle:
            pass

        Shape.register(Triangle)

        assert not hasattr(Triangle(), "describe")


class Testcollectionsの抽象基底クラス:
    def test_lenメソッドがあれば継承していなくてもSizedとみなされる(self) -> None:
        class Box:
            def __len__(self) -> int:
                return 0

        assert isinstance(Box(), Sized)

    def test_iterメソッドがあればIterableとみなされる(self) -> None:
        class Numbers:
            def __iter__(self) -> Iterator[int]:
                return iter([1, 2])

        assert isinstance(Numbers(), Iterable)

    def test_必要なメソッドが無ければみなされない(self) -> None:
        class Plain:
            pass

        assert not isinstance(Plain(), Sized)
