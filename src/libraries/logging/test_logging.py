import io
import logging
lazy from collections.abc import Callable, Iterator

import pytest

type Capture = tuple[logging.Logger, io.StringIO]


@pytest.fixture
def logger_name(request: pytest.FixtureRequest) -> str:
    # ロガーはプロセス全体で共有されるため, テストごとに別の名前を使う
    return f"learning.{request.node.name}"


def attach(logger: logging.Logger, level: int = logging.NOTSET) -> io.StringIO:
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setLevel(level)
    handler.setFormatter(logging.Formatter("%(levelname)s:%(message)s"))
    logger.addHandler(handler)
    return stream


@pytest.fixture
def isolated(logger_name: str) -> Iterator[Callable[[str], logging.Logger]]:
    """テスト用のロガーを作り, テスト後にハンドラを外す"""
    created: list[logging.Logger] = []

    def make(suffix: str = "") -> logging.Logger:
        logger = logging.getLogger(f"{logger_name}{suffix}")
        created.append(logger)
        return logger

    yield make
    for logger in created:
        logger.handlers.clear()


@pytest.fixture
def capture(isolated: Callable[[str], logging.Logger]) -> Capture:
    logger = isolated("")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    return logger, attach(logger)


class Testロガーの取得:
    def test_同じ名前なら同じロガーが返る(self, logger_name: str) -> None:
        assert logging.getLogger(logger_name) is logging.getLogger(logger_name)

    def test_ドット区切りの名前で親子関係ができる(self, logger_name: str) -> None:
        parent = logging.getLogger(logger_name)
        child = logging.getLogger(f"{logger_name}.db")

        assert child.parent is parent

    def test_レベルを設定しないと親のレベルを引き継ぐ(self, logger_name: str) -> None:
        logging.getLogger(logger_name).setLevel(logging.ERROR)
        child = logging.getLogger(f"{logger_name}.db")

        assert child.level == logging.NOTSET
        assert child.getEffectiveLevel() == logging.ERROR


class Testレベルによる絞り込み:
    def test_ロガーのレベル未満のログは出力されない(self, capture: Capture) -> None:
        logger, stream = capture
        logger.setLevel(logging.WARNING)

        logger.info("info")
        logger.warning("warning")

        assert stream.getvalue() == "WARNING:warning\n"

    def test_ハンドラのレベル未満のログはそのハンドラから出力されない(
        self, isolated: Callable[[str], logging.Logger]
    ) -> None:
        logger = isolated("")
        logger.setLevel(logging.DEBUG)
        logger.propagate = False
        all_stream = attach(logger, logging.DEBUG)
        error_stream = attach(logger, logging.ERROR)

        logger.info("info")
        logger.error("error")

        assert all_stream.getvalue() == "INFO:info\nERROR:error\n"
        assert error_stream.getvalue() == "ERROR:error\n"

    def test_出力されないレベルなら引数の文字列化も行われない(
        self, capture: Capture
    ) -> None:
        logger, _ = capture
        logger.setLevel(logging.WARNING)
        converted: list[str] = []

        class Expensive:
            def __str__(self) -> str:
                converted.append("str")
                return "expensive"

        logger.debug("value=%s", Expensive())

        assert converted == []


class Test親ロガーへの伝播:
    def test_子ロガーのログは親ロガーのハンドラからも出力される(
        self, isolated: Callable[[str], logging.Logger]
    ) -> None:
        parent = isolated("")
        parent.setLevel(logging.DEBUG)
        parent.propagate = False
        stream = attach(parent)

        isolated(".db").info("from child")

        assert stream.getvalue() == "INFO:from child\n"

    def test_propagateをFalseにすると親ロガーに伝わらない(
        self, isolated: Callable[[str], logging.Logger]
    ) -> None:
        parent = isolated("")
        parent.setLevel(logging.DEBUG)
        parent.propagate = False
        stream = attach(parent)
        child = isolated(".db")
        child.propagate = False

        child.info("from child")

        assert stream.getvalue() == ""


class Test出力の内容:
    def test_フォーマッタで出力の形式を決められる(self, capture: Capture) -> None:
        logger, stream = capture
        logger.handlers[0].setFormatter(
            logging.Formatter("[%(levelname)s] %(name)s - %(message)s")
        )

        logger.info("hello")

        assert stream.getvalue() == f"[INFO] {logger.name} - hello\n"

    def test_引数はパーセント形式で埋め込まれる(self, capture: Capture) -> None:
        logger, stream = capture

        logger.info("user=%s, count=%d", "alice", 3)

        assert stream.getvalue() == "INFO:user=alice, count=3\n"

    def test_exceptionは例外のトレースバックも出力する(self, capture: Capture) -> None:
        logger, stream = capture

        try:
            1 / 0  # noqa: B018
        except ZeroDivisionError:
            logger.exception("failed")

        output = stream.getvalue()
        assert output.startswith("ERROR:failed\n")
        assert "Traceback" in output
        assert "ZeroDivisionError: division by zero" in output


class Testpytestのcaplog:
    def test_caplogでログを記録して確かめられる(
        self, logger_name: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.INFO, logger=logger_name):
            logging.getLogger(logger_name).info("captured")

        assert caplog.messages == ["captured"]
        assert caplog.records[0].levelname == "INFO"
