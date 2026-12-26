from collections.abc import Mapping
from functools import cache
from types import MappingProxyType

import pytest


class Testfrozendictの基本:
    def test_キーワード引数から作れる(self) -> None:
        config = frozendict(host="localhost", port=8080)

        assert config["host"] == "localhost"
        assert config["port"] == 8080

    def test_dictのサブクラスではない(self) -> None:
        assert not isinstance(frozendict(), dict)

    def test_読み取り専用のMappingとして扱える(self) -> None:
        assert isinstance(frozendict(), Mapping)

    def test_同じ内容のdictと等しい(self) -> None:
        assert frozendict(a=1, b=2) == {"a": 1, "b": 2}

    def test_要素を変更しようとするとTypeErrorになる(self) -> None:
        config = frozendict(port=8080)

        with pytest.raises(TypeError, match="does not support item assignment"):
            config["port"] = 9090  # type: ignore[index]

    def test_要素を削除しようとするとTypeErrorになる(self) -> None:
        config = frozendict(port=8080)

        with pytest.raises(TypeError):
            del config["port"]  # type: ignore[attr-defined]

    def test_パイプ演算子で要素を上書きした新しいfrozendictを作れる(self) -> None:
        config = frozendict(host="localhost", port=8080)

        updated = config | {"port": 9090}

        assert updated == frozendict(host="localhost", port=9090)
        assert type(updated) is frozendict

    def test_パイプ演算子で作っても元のfrozendictは変わらない(self) -> None:
        config = frozendict(port=8080)

        _ = config | {"port": 9090}

        assert config == frozendict(port=8080)


class Testハッシュ可能であることの利点:
    def test_順序が違っても等しくハッシュ値も同じ(self) -> None:
        a = frozendict(x=1, y=2)
        b = frozendict(y=2, x=1)

        assert a == b
        assert hash(a) == hash(b)

    def test_setに入れると同じ内容は1つにまとまる(self) -> None:
        points = {frozendict(x=1, y=2), frozendict(y=2, x=1)}

        assert len(points) == 1

    def test_dictのキーにできる(self) -> None:
        labels = {frozendict(x=0, y=0): "原点"}

        assert labels[frozendict(y=0, x=0)] == "原点"

    def test_functools_cacheの引数にすると同じ内容の呼び出しはキャッシュされる(
        self,
    ) -> None:
        calls: list[frozendict[str, int]] = []

        @cache
        def total(prices: frozendict[str, int]) -> int:
            calls.append(prices)
            return sum(prices.values())

        assert total(frozendict(apple=100, banana=200)) == 300
        assert total(frozendict(banana=200, apple=100)) == 300
        assert len(calls) == 1

    def test_dictはハッシュできないのでfunctools_cacheの引数にできない(self) -> None:
        @cache
        def total(prices: Mapping[str, int]) -> int:
            return sum(prices.values())

        with pytest.raises(TypeError, match="unhashable type: 'dict'"):
            total({"apple": 100})  # type: ignore[arg-type]


class Test浅い不変性:
    def test_値に入れたリストは変更できてしまう(self) -> None:
        settings = frozendict(tags=["a", "b"])

        settings["tags"].append("c")

        assert settings["tags"] == ["a", "b", "c"]

    def test_値に変更可能なオブジェクトがあるとハッシュできない(self) -> None:
        settings = frozendict(tags=["a", "b"])

        with pytest.raises(TypeError, match="unhashable type: 'list'"):
            hash(settings)

    def test_値もタプルにすればハッシュできる(self) -> None:
        settings = frozendict(tags=("a", "b"))

        assert isinstance(hash(settings), int)


class TestMappingProxyTypeとの違い:
    def test_MappingProxyTypeには元のdictの変更が見える(self) -> None:
        source = {"a": 1}
        proxy = MappingProxyType(source)

        source["b"] = 2

        assert proxy == {"a": 1, "b": 2}

    def test_frozendictは作成時のコピーなので元のdictの変更は見えない(self) -> None:
        source = {"a": 1}
        frozen = frozendict(source)

        source["b"] = 2

        assert frozen == {"a": 1}

    def test_MappingProxyType経由では変更できない(self) -> None:
        proxy = MappingProxyType({"a": 1})

        with pytest.raises(TypeError, match="does not support item assignment"):
            proxy["a"] = 2  # type: ignore[index]

    def test_MappingProxyTypeはハッシュできない(self) -> None:
        proxy = MappingProxyType({"a": 1})

        with pytest.raises(TypeError, match="unhashable type"):
            hash(proxy)


class Testfrozenset:
    def test_集合演算は新しいfrozensetを返す(self) -> None:
        admins = frozenset({"alice", "bob"})

        merged = admins | {"charlie"}

        assert merged == frozenset({"alice", "bob", "charlie"})
        assert type(merged) is frozenset
        assert admins == frozenset({"alice", "bob"})

    def test_addなどの変更メソッドは無い(self) -> None:
        assert not hasattr(frozenset(), "add")
        assert not hasattr(frozenset(), "remove")

    def test_dictのキーにできる(self) -> None:
        roles = {frozenset({"read", "write"}): "編集者"}

        assert roles[frozenset({"write", "read"})] == "編集者"
