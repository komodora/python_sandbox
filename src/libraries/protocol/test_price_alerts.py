import textwrap
from pathlib import Path

from mypy import api
from price_alerts import FixedPrices, check_prices, main
lazy import pytest

HERE = Path(__file__).parent


def typecheck(code: str, monkeypatch: pytest.MonkeyPatch) -> tuple[str, int]:
    """code を mypy で型チェックし, 出力と終了コードを返す"""
    # リポジトリの設定は読まない. ignore_missing_imports が効くと,
    # price_alerts が見つからなくても Any 扱いになり, エラーを確かめられない
    monkeypatch.setenv("MYPYPATH", str(HERE))
    stdout, _, status = api.run(
        ["--no-incremental", "--config-file=", "-c", textwrap.dedent(code)]
    )
    return stdout, status


class RecordingNotifier:
    """Notifier を継承しないテスト用の偽物. notify を持つだけで Notifier として渡せる"""

    def __init__(self) -> None:
        self.messages: list[str] = []

    def notify(self, message: str) -> None:
        self.messages.append(message)


class Test価格の確認:
    def test_上限を超えた銘柄だけを通知して返す(self) -> None:
        notifier = RecordingNotifier()
        source = FixedPrices({"AAPL": 210.0, "GOOG": 180.0})

        exceeded = check_prices(source, notifier, {"AAPL": 200.0, "GOOG": 190.0})

        assert exceeded == ["AAPL"]
        assert notifier.messages == ["AAPL が上限を超えた: 210.0 > 200.0"]

    def test_上限と同じ価格なら通知しない(self) -> None:
        notifier = RecordingNotifier()

        exceeded = check_prices(FixedPrices({"AAPL": 200.0}), notifier, {"AAPL": 200.0})

        assert exceeded == []
        assert notifier.messages == []


class Test型チェック:
    def test_メソッドの形が合えば継承しなくても型チェックを通る(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        _, status = typecheck(
            """
            from price_alerts import FixedPrices, check_prices

            class Silent:
                def notify(self, message: str) -> None: ...

            check_prices(FixedPrices({}), Silent(), {})
            """,
            monkeypatch,
        )

        assert status == 0

    def test_必要なメソッドが無ければ型チェックでエラーになる(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        stdout, status = typecheck(
            """
            from price_alerts import FixedPrices, check_prices

            class Silent:
                def send(self, message: str) -> None: ...

            check_prices(FixedPrices({}), Silent(), {})
            """,
            monkeypatch,
        )

        assert status == 1
        assert 'has incompatible type "Silent"; expected "Notifier"' in stdout


class Testアプリの入口:
    def test_上限を超えた銘柄を表示して0を返す(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert main() == 0

        assert capsys.readouterr().out.splitlines() == [
            "AAPL が上限を超えた: 210.0 > 200.0",
            "MSFT が上限を超えた: 450.0 > 400.0",
        ]
