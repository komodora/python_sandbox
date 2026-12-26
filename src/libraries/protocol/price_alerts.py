"""typing.Protocol の標準的な使い方: 使う側が必要なメソッドだけを型として宣言する."""

import sys
from typing import Protocol
lazy from collections.abc import Mapping


# 使う側 (check_prices) が必要とするメソッドだけを宣言する. 実装クラスは継承しなくてよい
class PriceSource(Protocol):
    def price_of(self, symbol: str) -> float: ...


class Notifier(Protocol):
    def notify(self, message: str) -> None: ...


def check_prices(
    source: PriceSource, notifier: Notifier, limits: Mapping[str, float]
) -> list[str]:
    """価格が上限を超えた銘柄を通知し, その銘柄を返す"""
    exceeded = []
    for symbol, limit in limits.items():
        price = source.price_of(symbol)
        if price > limit:
            notifier.notify(f"{symbol} が上限を超えた: {price} > {limit}")
            exceeded.append(symbol)
    return exceeded


class FixedPrices:
    """PriceSource を継承していないが, price_of を持つので PriceSource として渡せる"""

    def __init__(self, prices: Mapping[str, float]) -> None:
        self._prices = prices

    def price_of(self, symbol: str) -> float:
        return self._prices[symbol]


class ConsoleNotifier:
    def notify(self, message: str) -> None:
        print(message)


def main() -> int:
    source = FixedPrices({"AAPL": 210.0, "GOOG": 180.0, "MSFT": 450.0})
    limits = {"AAPL": 200.0, "GOOG": 190.0, "MSFT": 400.0}
    check_prices(source, ConsoleNotifier(), limits)
    return 0


if __name__ == "__main__":
    sys.exit(main())
