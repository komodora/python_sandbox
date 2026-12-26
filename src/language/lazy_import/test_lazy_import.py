import sys
import types
lazy from collections.abc import Iterator

import pytest

MODULE_NAME = "sample_module"

type Namespace = dict[str, object]


@pytest.fixture
def namespace() -> Iterator[Namespace]:
    # 関数内に lazy import は書けないため, テストごとに新しい名前空間で exec する.
    # 読み込んだモジュールは sys.modules に残り, テストの順番で結果が変わるので取り除く
    sys.modules.pop(MODULE_NAME, None)
    yield {}
    sys.modules.pop(MODULE_NAME, None)


def run(source: str, namespace: Namespace) -> None:
    exec(source, namespace)  # noqa: S102


def evaluate(expression: str, namespace: Namespace) -> object:
    return eval(expression, namespace)  # noqa: S307


class Test読み込みの遅延:
    def test_最初に使うまでモジュールは読み込まれない(
        self, namespace: Namespace
    ) -> None:
        run(f"lazy import {MODULE_NAME}", namespace)

        assert MODULE_NAME not in sys.modules

    def test_使う前の名前には代理オブジェクトが束縛されている(
        self, namespace: Namespace
    ) -> None:
        run(f"lazy import {MODULE_NAME}", namespace)

        assert isinstance(namespace[MODULE_NAME], types.LazyImportType)

    def test_名前を使った時点でモジュールが読み込まれる(
        self, namespace: Namespace
    ) -> None:
        run(f"lazy import {MODULE_NAME}", namespace)

        assert evaluate(f"{MODULE_NAME}.VALUE", namespace) == 42
        assert MODULE_NAME in sys.modules

    def test_使った後の名前は本物のモジュールに置き換わる(
        self, namespace: Namespace
    ) -> None:
        run(f"lazy import {MODULE_NAME}", namespace)
        evaluate(MODULE_NAME, namespace)

        assert isinstance(namespace[MODULE_NAME], types.ModuleType)

    def test_from_import_でも使うまで読み込まれない(self, namespace: Namespace) -> None:
        run(f"lazy from {MODULE_NAME} import greet", namespace)

        assert MODULE_NAME not in sys.modules
        assert evaluate("greet('Alice')", namespace) == "こんにちは, Alice"
        assert MODULE_NAME in sys.modules


class Testエラーの遅延:
    def test_存在しないモジュールでもimport文ではエラーにならない(
        self, namespace: Namespace
    ) -> None:
        run("lazy import not_exist_module", namespace)

    def test_存在しないモジュールは使った時点でModuleNotFoundErrorになる(
        self, namespace: Namespace
    ) -> None:
        run("lazy import not_exist_module", namespace)

        with pytest.raises(ModuleNotFoundError, match="not_exist_module"):
            evaluate("not_exist_module.anything", namespace)


class Test書ける場所の制限:
    def test_関数の中では書けない(self) -> None:
        source = "def f():\n    lazy import json\n"

        with pytest.raises(SyntaxError, match="inside functions"):
            compile(source, "<test>", "exec")

    def test_tryの中では書けない(self) -> None:
        source = "try:\n    lazy import json\nexcept ImportError:\n    pass\n"

        with pytest.raises(SyntaxError, match="inside try/except blocks"):
            compile(source, "<test>", "exec")

    def test_スターimportには付けられない(self) -> None:
        with pytest.raises(SyntaxError):
            compile("lazy from json import *", "<test>", "exec")
