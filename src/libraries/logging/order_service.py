"""ログを出す側 (ライブラリやアプリの各モジュール) の基本的な書き方."""

import logging

# モジュールごとに __name__ でロガーを作る. ロガー名からログの出どころが分かる
logger = logging.getLogger(__name__)


class OutOfStockError(Exception):
    pass


def place_order(stock: dict[str, int], item: str, quantity: int) -> int:
    """在庫を引き当て, 残りの在庫数を返す"""
    if quantity <= 0:
        msg = f"数量は1以上にする: {quantity}"
        raise ValueError(msg)

    # 引数は f-string で埋め込まず渡す. 出力されないレベルなら文字列化も行われない
    logger.debug("注文を受け付けた: item=%s, quantity=%d", item, quantity)

    available = stock.get(item, 0)
    if available < quantity:
        logger.warning(
            "在庫が足りない: item=%s, requested=%d, available=%d",
            item,
            quantity,
            available,
        )
        raise OutOfStockError(item)

    stock[item] = available - quantity
    logger.info("注文を確定した: item=%s, remaining=%d", item, stock[item])
    return stock[item]


def process_orders(stock: dict[str, int], orders: list[tuple[str, int]]) -> int:
    """注文をまとめて処理し, 確定した件数を返す. 失敗した注文は飛ばして続ける"""
    succeeded = 0
    for item, quantity in orders:
        try:
            place_order(stock, item, quantity)
        except OutOfStockError:
            # place_order で WARNING を出しているので, ここでは何もしない
            continue
        except ValueError:
            # 想定外の失敗は exception() で記録し, トレースバックも残す
            logger.exception("注文を処理できなかった: item=%s", item)
            continue
        succeeded += 1
    return succeeded
