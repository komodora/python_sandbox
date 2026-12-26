from collections.abc import Mapping
from functools import cache
from types import MappingProxyType


def show_basics() -> None:
    """frozendict の基本: 作り方と変更できないこと"""
    print("=== frozendict の基本 ===")
    config = frozendict(host="localhost", port=8080)
    print(f"作成: {config}")
    print(f"dict のサブクラスではない: {not isinstance(config, dict)}")
    print(f"Mapping としては扱える: {isinstance(config, Mapping)}")
    print(f"dict と同じ内容なら等しい: {config == {'host': 'localhost', 'port': 8080}}")

    try:
        config["port"] = 9090  # type: ignore[index]
    except TypeError as e:
        print(f"変更しようとすると TypeError: {e}")

    # 変更の代わりに, | で新しい frozendict を作る
    updated = config | {"port": 9090}
    print(f"| で新しく作る: {updated}, 元は {config}")
    print()


@cache
def total(prices: frozendict[str, int]) -> int:
    print("  (計算を実行)")
    return sum(prices.values())


def show_hashable() -> None:
    """ハッシュ可能なので, dict のキーや set の要素, キャッシュの引数にできる"""
    print("=== ハッシュ可能であることの利点 ===")
    a = frozendict(x=1, y=2)
    b = frozendict(y=2, x=1)
    print(f"順序が違っても等しく, ハッシュも同じ: {a == b}, {hash(a) == hash(b)}")
    unique = {a, b}
    print(f"set に入れると重複が除かれる: {unique}")

    labels = {frozendict(x=0, y=0): "原点", frozendict(x=1, y=0): "x 軸上"}
    print(f"dict のキーにする: {labels[frozendict(y=0, x=0)]}")

    prices = frozendict(apple=100, banana=200)
    print(f"functools.cache の引数にする: {total(prices)}")
    same_prices = frozendict(banana=200, apple=100)
    print(f"同じ内容で呼ぶとキャッシュが使われる: {total(same_prices)}")

    try:
        total({"apple": 100})  # type: ignore[arg-type]
    except TypeError as e:
        print(f"dict はハッシュできないのでキャッシュできない: {e}")
    print()


def show_shallow_immutability() -> None:
    """変更できないのは frozendict 自身だけで, 中の値までは凍らない"""
    print("=== 浅い不変性 ===")
    settings = frozendict(tags=["a", "b"])
    settings["tags"].append("c")
    print(f"値のリストは変更できてしまう: {settings}")

    try:
        hash(settings)
    except TypeError as e:
        print(f"値が変更可能だとハッシュできない: {e}")

    frozen_settings = frozendict(tags=("a", "b"))
    print(f"値もタプルにすればハッシュできる: {hash(frozen_settings) is not None}")
    print()


def show_mapping_proxy() -> None:
    """MappingProxyType は読み取り専用の「見え方」で, 元の dict の変更が反映される"""
    print("=== MappingProxyType との違い ===")
    source = {"a": 1}
    proxy = MappingProxyType(source)
    frozen = frozendict(source)

    source["b"] = 2
    print(f"元の dict を変更した後の proxy: {dict(proxy)}  <- 変更が見える")
    print(f"元の dict を変更した後の frozendict: {frozen}  <- コピーなので変わらない")

    try:
        proxy["c"] = 3  # type: ignore[index]
    except TypeError as e:
        print(f"proxy 経由では変更できない: {e}")
    print()


def show_frozenset() -> None:
    """frozenset は set の不変版. frozendict と同じくハッシュ可能"""
    print("=== frozenset ===")
    admins = frozenset({"alice", "bob"})
    print(f"作成: {admins}")
    print(f"集合演算は新しい frozenset を返す: {admins | {'charlie'}}")

    try:
        admins.add("charlie")  # type: ignore[attr-defined]
    except AttributeError as e:
        print(f"add などの変更メソッドは無い: {e}")

    permissions = {
        frozenset({"read"}): "閲覧者",
        frozenset({"read", "write"}): "編集者",
    }
    print(f"dict のキーにする: {permissions[frozenset({'write', 'read'})]}")
    print()


def main() -> None:
    print()
    show_basics()
    show_hashable()
    show_shallow_immutability()
    show_mapping_proxy()
    show_frozenset()


if __name__ == "__main__":
    main()
