import os
lazy from collections.abc import Callable, Iterator
lazy from pathlib import Path

import pytest
from dotenv import dotenv_values, load_dotenv


@pytest.fixture
def write_env(tmp_path: Path) -> Callable[[str], Path]:
    def write(content: str) -> Path:
        path = tmp_path / ".env"
        path.write_text(content, encoding="utf-8")
        return path

    return write


ENV_NAMES = ["APP_NAME", "APP_PORT", "HOST", "URL"]


@pytest.fixture(autouse=True)
def clean_environ() -> Iterator[None]:
    # load_dotenv は os.environ を直接書き換えるため, テストの前後で元の状態に戻す
    saved = {name: os.environ.pop(name) for name in ENV_NAMES if name in os.environ}
    yield
    for name in ENV_NAMES:
        os.environ.pop(name, None)
    os.environ.update(saved)


class Test環境変数への読み込み:
    def test_ファイルの値を環境変数に読み込む(
        self, write_env: Callable[[str], Path]
    ) -> None:
        load_dotenv(write_env("APP_NAME=sandbox\n"))

        assert os.environ["APP_NAME"] == "sandbox"

    def test_値は文字列として読み込まれる(
        self, write_env: Callable[[str], Path]
    ) -> None:
        load_dotenv(write_env("APP_PORT=8080\n"))

        assert os.environ["APP_PORT"] == "8080"

    def test_既にある環境変数は上書きしない(
        self, write_env: Callable[[str], Path], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("APP_NAME", "from-environ")

        load_dotenv(write_env("APP_NAME=from-file\n"))

        assert os.environ["APP_NAME"] == "from-environ"

    def test_overrideを付けると既にある環境変数も上書きする(
        self, write_env: Callable[[str], Path], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("APP_NAME", "from-environ")

        load_dotenv(write_env("APP_NAME=from-file\n"), override=True)

        assert os.environ["APP_NAME"] == "from-file"

    def test_ファイルが無くてもエラーにならずFalseを返す(self, tmp_path: Path) -> None:
        assert load_dotenv(tmp_path / "missing.env") is False


class Test環境変数に触れない値の取り出し:
    def test_環境変数には触れずにdictとして返す(
        self, write_env: Callable[[str], Path]
    ) -> None:
        values = dotenv_values(write_env("APP_NAME=sandbox\n"))

        assert values == {"APP_NAME": "sandbox"}
        assert "APP_NAME" not in os.environ

    def test_コメント行と行末のコメントは無視される(
        self, write_env: Callable[[str], Path]
    ) -> None:
        values = dotenv_values(write_env("# comment\nAPP_NAME=sandbox # memo\n"))

        assert values == {"APP_NAME": "sandbox"}

    def test_引用符で囲むと空白を含む値を書ける(
        self, write_env: Callable[[str], Path]
    ) -> None:
        values = dotenv_values(write_env('APP_NAME="hello world"\n'))

        assert values["APP_NAME"] == "hello world"

    def test_イコールの後が空なら空文字になる(
        self, write_env: Callable[[str], Path]
    ) -> None:
        assert dotenv_values(write_env("APP_NAME=\n"))["APP_NAME"] == ""

    def test_イコールが無いキーはNoneになる(
        self, write_env: Callable[[str], Path]
    ) -> None:
        assert dotenv_values(write_env("APP_NAME\n"))["APP_NAME"] is None


class Test変数の展開:
    def test_同じファイルで先に定義した変数を参照できる(
        self, write_env: Callable[[str], Path]
    ) -> None:
        values = dotenv_values(write_env("HOST=localhost\nURL=http://${HOST}:80\n"))

        assert values["URL"] == "http://localhost:80"

    def test_ファイルに無い変数は環境変数から展開される(
        self, write_env: Callable[[str], Path], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HOST", "example.com")

        values = dotenv_values(write_env("URL=http://${HOST}\n"))

        assert values["URL"] == "http://example.com"

    def test_どこにも無い変数は空文字に展開される(
        self, write_env: Callable[[str], Path]
    ) -> None:
        values = dotenv_values(write_env("URL=http://${HOST}\n"))

        assert values["URL"] == "http://"

    def test_interpolateをFalseにすると展開しない(
        self, write_env: Callable[[str], Path]
    ) -> None:
        values = dotenv_values(
            write_env("HOST=localhost\nURL=http://${HOST}\n"), interpolate=False
        )

        assert values["URL"] == "http://${HOST}"
