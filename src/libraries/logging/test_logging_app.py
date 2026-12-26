import logging
import re
lazy from collections.abc import Callable, Iterator
lazy from pathlib import Path

import pytest
from logging_app import DEFAULT_CONFIG, configure_logging, load_logging_config, main

SERVICE = "order_service"

BASE_CONFIG = """
version = 1
disable_existing_loggers = false

[formatters.simple]
format = "%(levelname)s %(name)s: %(message)s"

[handlers.console]
class = "logging.StreamHandler"
formatter = "simple"
stream = "ext://sys.stderr"

[root]
level = "INFO"
handlers = ["console"]
"""


@pytest.fixture(autouse=True)
def restore_loggers() -> Iterator[None]:
    # dictConfig はプロセス全体で共有するロガーを書き換えるので, テスト後に戻す
    root, service = logging.getLogger(), logging.getLogger(SERVICE)
    saved = (root.handlers[:], root.level, service.level, service.disabled)
    yield
    root.handlers[:], root.level = saved[0], saved[1]
    service.setLevel(saved[2])
    service.disabled = saved[3]


@pytest.fixture
def write_config(tmp_path: Path) -> Callable[[str], Path]:
    def write(content: str) -> Path:
        path = tmp_path / "logging.toml"
        path.write_text(content, encoding="utf-8")
        return path

    return write


class Test設定ファイルの読み込み:
    def test_TOMLをdictConfigに渡せるdictとして読み込む(self) -> None:
        config = load_logging_config(DEFAULT_CONFIG)

        assert config["version"] == 1
        assert config["root"] == {"level": "INFO", "handlers": ["console"]}

    def test_既定の設定ではdisable_existing_loggersをFalseにしている(self) -> None:
        assert load_logging_config(DEFAULT_CONFIG)["disable_existing_loggers"] is False


class Test設定の効き方:
    def test_ルートロガーの設定が各モジュールのロガーにも効く(
        self, write_config: Callable[[str], Path], capsys: pytest.CaptureFixture[str]
    ) -> None:
        configure_logging(load_logging_config(write_config(BASE_CONFIG)))

        logging.getLogger(SERVICE).info("hello")

        assert capsys.readouterr().err == "INFO order_service: hello\n"

    def test_設定したレベル未満のログは出力されない(
        self, write_config: Callable[[str], Path], capsys: pytest.CaptureFixture[str]
    ) -> None:
        configure_logging(load_logging_config(write_config(BASE_CONFIG)))

        logging.getLogger(SERVICE).debug("hidden")

        assert capsys.readouterr().err == ""

    def test_ロガー名のセクションでモジュールごとにレベルを変えられる(
        self, write_config: Callable[[str], Path], capsys: pytest.CaptureFixture[str]
    ) -> None:
        content = BASE_CONFIG + '\n[loggers.order_service]\nlevel = "DEBUG"\n'
        configure_logging(load_logging_config(write_config(content)))

        logging.getLogger(SERVICE).debug("detail")
        logging.getLogger("other").debug("hidden")

        assert capsys.readouterr().err == "DEBUG order_service: detail\n"

    def test_disable_existing_loggersがTrueだと先に作られたロガーのログが消える(
        self, write_config: Callable[[str], Path], capsys: pytest.CaptureFixture[str]
    ) -> None:
        content = BASE_CONFIG.replace(
            "disable_existing_loggers = false", "disable_existing_loggers = true"
        )
        configure_logging(load_logging_config(write_config(content)))

        logging.getLogger(SERVICE).warning("lost")

        assert logging.getLogger(SERVICE).disabled
        assert capsys.readouterr().err == ""

    def test_verboseを付けるとルートロガーのレベルをDEBUGにする(
        self, write_config: Callable[[str], Path], capsys: pytest.CaptureFixture[str]
    ) -> None:
        configure_logging(load_logging_config(write_config(BASE_CONFIG)), verbose=True)

        logging.getLogger(SERVICE).debug("detail")

        assert capsys.readouterr().err == "DEBUG order_service: detail\n"

    def test_verboseは読み込んだ設定のdictを書き換えない(
        self, write_config: Callable[[str], Path]
    ) -> None:
        config = load_logging_config(write_config(BASE_CONFIG))

        configure_logging(config, verbose=True)

        assert config["root"]["level"] == "INFO"


class Testアプリの入口:
    def test_既定の設定ファイルで日時とレベルとロガー名を付けて出力する(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert main([]) == 0

        first_line = capsys.readouterr().err.splitlines()[0]
        timestamp = r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}"
        pattern = rf"{timestamp} INFO     order_service: 注文を確定した: .*"
        assert re.fullmatch(pattern, first_line)

    def test_既定ではDEBUGを出さない(self, capsys: pytest.CaptureFixture[str]) -> None:
        main([])

        assert "DEBUG" not in capsys.readouterr().err

    def test_verboseを付けるとDEBUGも出す(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        main(["--verbose"])

        assert "DEBUG    order_service: 注文を受け付けた" in capsys.readouterr().err

    def test_configで別の設定ファイルを使える(
        self, write_config: Callable[[str], Path], capsys: pytest.CaptureFixture[str]
    ) -> None:
        main(["--config", str(write_config(BASE_CONFIG))])

        assert "INFO order_service: 注文を確定した" in capsys.readouterr().err

    def test_想定外の失敗はトレースバック付きで出力される(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        main([])

        err = capsys.readouterr().err
        assert "ERROR    order_service: 注文を処理できなかった: item=apple" in err
        assert "Traceback (most recent call last)" in err
