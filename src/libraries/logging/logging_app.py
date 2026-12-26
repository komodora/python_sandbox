"""ログを設定する側 (アプリの入口) の基本的な書き方."""

import argparse
import logging
import logging.config
import sys
import tomllib
from pathlib import Path
from typing import Any
lazy from collections.abc import Sequence

from order_service import process_orders

DEFAULT_CONFIG = Path(__file__).with_name("logging.toml")

logger = logging.getLogger(__name__)


def load_logging_config(path: Path) -> dict[str, Any]:
    with path.open("rb") as file:
        return tomllib.load(file)


def configure_logging(config: dict[str, Any], *, verbose: bool = False) -> None:
    """設定をルートロガーなどに反映する. アプリの入口で1回だけ呼ぶ"""
    if verbose:
        config = {**config, "root": {**config.get("root", {}), "level": "DEBUG"}}
    logging.config.dictConfig(config)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-v", "--verbose", action="store_true", help="DEBUG も出す")
    parser.add_argument(
        "--config", type=Path, default=DEFAULT_CONFIG, help="ログの設定ファイル"
    )
    args = parser.parse_args(argv)

    configure_logging(load_logging_config(args.config), verbose=args.verbose)

    stock = {"apple": 3, "banana": 1}
    orders = [("apple", 2), ("banana", 2), ("apple", 0), ("apple", 1)]
    succeeded = process_orders(stock, orders)
    logger.info("処理を終えた: succeeded=%d, total=%d", succeeded, len(orders))
    return 0


if __name__ == "__main__":
    sys.exit(main())
