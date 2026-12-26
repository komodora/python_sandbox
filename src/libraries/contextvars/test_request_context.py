import asyncio
import logging
lazy from collections.abc import Iterator

import pytest
from request_context import (
    RequestIdFilter,
    handle_request,
    main,
    request_id,
    request_scope,
    serve,
)


@pytest.fixture
def records(caplog: pytest.LogCaptureFixture) -> pytest.LogCaptureFixture:
    caplog.handler.addFilter(RequestIdFilter())
    caplog.set_level(logging.INFO, logger="request_context")
    return caplog


def request_id_of(caplog: pytest.LogCaptureFixture, message: str) -> str:
    [record] = [r for r in caplog.records if r.getMessage() == message]
    # LogRecord の型には無い, フィルタが足した属性なので vars で取り出す
    return vars(record)["request_id"]


@pytest.fixture
def restore_root_logger() -> Iterator[None]:
    # main はプロセス全体で共有する root ロガーにハンドラを足すので, テスト後に戻す
    root = logging.getLogger()
    saved = (root.handlers[:], root.level)
    yield
    root.handlers[:], root.level = saved


class Testリクエストのスコープ:
    def test_スコープの中では設定した値が読める(self) -> None:
        with request_scope("req-1"):
            assert request_id.get() == "req-1"

    def test_スコープを抜けると既定値に戻る(self) -> None:
        with request_scope("req-1"):
            pass

        assert request_id.get() == "-"

    def test_入れ子のスコープを抜けると外側の値に戻る(self) -> None:
        with request_scope("outer"):
            with request_scope("inner"):
                pass

            assert request_id.get() == "outer"


class Testasyncioのタスクへの引き継ぎ:
    def test_子タスクは呼び出し元の値を引き継ぐ(
        self, records: pytest.LogCaptureFixture
    ) -> None:
        asyncio.run(handle_request("req-1", ["alice"]))

        assert request_id_of(records, "ユーザーを読み込む: alice") == "req-1"

    def test_子タスクで値を変えても呼び出し元には影響しない(self) -> None:
        async def child() -> None:
            request_id.set("changed")

        async def parent() -> str:
            with request_scope("req-1"):
                await asyncio.create_task(child())
                return request_id.get()

        assert asyncio.run(parent()) == "req-1"

    def test_並行に処理してもリクエストのIDは混ざらない(
        self, records: pytest.LogCaptureFixture
    ) -> None:
        results = asyncio.run(serve({"req-1": ["alice", "bob"], "req-2": ["carol"]}))

        assert results == {"req-1": ["Alice", "Bob"], "req-2": ["Carol"]}
        assert request_id_of(records, "ユーザーを読み込む: alice") == "req-1"
        assert request_id_of(records, "ユーザーを読み込む: bob") == "req-1"
        assert request_id_of(records, "ユーザーを読み込む: carol") == "req-2"


@pytest.mark.usefixtures("restore_root_logger")
class Testアプリの入口:
    def test_リクエストのIDを付けてログを出す(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert main() == 0

        err = capsys.readouterr().err
        assert "[-] INFO サーバーを起動した" in err
        assert "[req-1] INFO ユーザーを読み込む: alice" in err
        assert "[req-2] INFO ユーザーを読み込む: carol" in err
