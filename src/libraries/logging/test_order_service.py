import logging

import pytest
from order_service import OutOfStockError, place_order, process_orders

LOGGER_NAME = "order_service"


@pytest.fixture
def stock() -> dict[str, int]:
    return {"apple": 3}


class Testログを出す側の書き方:
    def test_ロガー名はモジュール名になる(
        self, stock: dict[str, int], caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.INFO, logger=LOGGER_NAME):
            place_order(stock, "apple", 1)

        assert caplog.records[0].name == LOGGER_NAME

    def test_ログを出す側ではハンドラを設定しない(self) -> None:
        assert logging.getLogger(LOGGER_NAME).handlers == []

    def test_メッセージと引数は分けて記録される(
        self, stock: dict[str, int], caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.INFO, logger=LOGGER_NAME):
            place_order(stock, "apple", 1)

        record = caplog.records[0]
        assert record.msg == "注文を確定した: item=%s, remaining=%d"
        assert record.args == ("apple", 2)
        assert record.getMessage() == "注文を確定した: item=apple, remaining=2"


class Testレベルの使い分け:
    def test_処理の詳細はDEBUGで記録する(
        self, stock: dict[str, int], caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG, logger=LOGGER_NAME):
            place_order(stock, "apple", 1)

        assert (logging.DEBUG, "注文を受け付けた: item=apple, quantity=1") in [
            (record.levelno, record.getMessage()) for record in caplog.records
        ]

    def test_レベルがINFOならDEBUGは記録されない(
        self, stock: dict[str, int], caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.INFO, logger=LOGGER_NAME):
            place_order(stock, "apple", 1)

        assert [record.levelname for record in caplog.records] == ["INFO"]

    def test_正常に終わった処理の結果はINFOで記録する(
        self, stock: dict[str, int], caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.INFO, logger=LOGGER_NAME):
            place_order(stock, "apple", 1)

        assert caplog.messages == ["注文を確定した: item=apple, remaining=2"]

    def test_想定内の失敗はWARNINGで記録して例外を投げる(
        self, stock: dict[str, int], caplog: pytest.LogCaptureFixture
    ) -> None:
        with (
            caplog.at_level(logging.INFO, logger=LOGGER_NAME),
            pytest.raises(OutOfStockError),
        ):
            place_order(stock, "apple", 5)

        assert caplog.records[0].levelname == "WARNING"
        assert caplog.messages == [
            "在庫が足りない: item=apple, requested=5, available=3"
        ]

    def test_想定外の失敗はexceptionでERRORとトレースバックを記録する(
        self, stock: dict[str, int], caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.INFO, logger=LOGGER_NAME):
            process_orders(stock, [("apple", 0)])

        record = caplog.records[0]
        assert record.levelname == "ERROR"
        assert isinstance(record.exc_info, tuple)
        assert record.exc_info[0] is ValueError


class Test失敗しても処理を続ける:
    def test_失敗した注文を飛ばして確定した件数を返す(
        self, stock: dict[str, int]
    ) -> None:
        orders = [("apple", 2), ("apple", 5), ("apple", 0), ("apple", 1)]

        assert process_orders(stock, orders) == 2
        assert stock == {"apple": 0}
