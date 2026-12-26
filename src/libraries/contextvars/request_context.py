"""contextvars の標準的な使い方: リクエストごとの値を, 引数で渡さずに奥まで届ける."""

import asyncio
import logging
import sys
from contextlib import contextmanager
from contextvars import ContextVar
lazy from collections.abc import Iterator

logger = logging.getLogger(__name__)

# モジュールの最上位で1度だけ作る. 関数の中で作ると, 呼ぶたびに別の変数になる
request_id: ContextVar[str] = ContextVar("request_id", default="-")


@contextmanager
def request_scope(value: str) -> Iterator[None]:
    """with の間だけ request_id を value にする"""
    token = request_id.set(value)
    try:
        yield
    finally:
        # set の前の値に戻す. 入れ子にしても外側の値が残る
        request_id.reset(token)


class RequestIdFilter(logging.Filter):
    """ログに現在の request_id を付ける"""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id.get()
        return True


async def load_user(name: str) -> str:
    # request_id を引数で受け取っていないが, ログには呼び出し元のリクエストの ID が付く
    logger.info("ユーザーを読み込む: %s", name)
    await asyncio.sleep(0)
    return name.title()


async def handle_request(rid: str, names: list[str]) -> list[str]:
    with request_scope(rid):
        logger.info("リクエストを受け付けた")
        # 子タスクは, 作った時点のコンテキストの複製で動く
        async with asyncio.TaskGroup() as group:
            tasks = [group.create_task(load_user(name)) for name in names]
        logger.info("リクエストを処理した")
        return [task.result() for task in tasks]


async def serve(requests: dict[str, list[str]]) -> dict[str, list[str]]:
    """複数のリクエストを並行に処理する"""
    results = await asyncio.gather(
        *(handle_request(rid, names) for rid, names in requests.items())
    )
    return dict(zip(requests, results, strict=True))


def configure_logging() -> None:
    # フィルタはロガーではなくハンドラに付ける. どのモジュールのログにも ID が付く
    handler = logging.StreamHandler()
    handler.addFilter(RequestIdFilter())
    handler.setFormatter(
        logging.Formatter("[%(request_id)s] %(levelname)s %(message)s")
    )
    root = logging.getLogger()
    root.addHandler(handler)
    root.setLevel(logging.INFO)


def main() -> int:
    configure_logging()
    logger.info("サーバーを起動した")
    asyncio.run(serve({"req-1": ["alice", "bob"], "req-2": ["carol"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
