import os
from pathlib import Path
lazy from collections.abc import Callable, Iterator

import pytest
from app_settings import (
    Settings,
    SettingsError,
    load_settings,
    main,
    settings_from_env,
)

ENV_NAMES = ["APP_NAME", "APP_PORT", "DEBUG", "DATABASE_URL"]
EXAMPLE = Path(__file__).with_name(".env.example")


@pytest.fixture(autouse=True)
def clean_environ() -> Iterator[None]:
    # load_dotenv は os.environ を直接書き換えるため, テストの前後で元の状態に戻す
    saved = {name: os.environ.pop(name) for name in ENV_NAMES if name in os.environ}
    yield
    for name in ENV_NAMES:
        os.environ.pop(name, None)
    os.environ.update(saved)


@pytest.fixture
def write_env(tmp_path: Path) -> Callable[[str], Path]:
    def write(content: str) -> Path:
        path = tmp_path / ".env"
        path.write_text(content, encoding="utf-8")
        return path

    return write


class Test環境変数から設定を作る:
    def test_文字列の値をそれぞれの型に変換する(self) -> None:
        env = {"APP_PORT": "9000", "DEBUG": "true", "DATABASE_URL": "sqlite://"}

        settings = settings_from_env(env)

        assert settings.port == 9000
        assert settings.debug is True

    def test_設定されていない項目は既定値になる(self) -> None:
        assert settings_from_env({"DATABASE_URL": "sqlite://"}) == Settings(
            app_name="sandbox", port=8000, debug=False, database_url="sqlite://"
        )

    @pytest.mark.parametrize("value", ["1", "true", "True", "yes", "on"])
    def test_DEBUGは真を表す文字列ならTrueになる(self, value: str) -> None:
        env = {"DEBUG": value, "DATABASE_URL": "sqlite://"}

        assert settings_from_env(env).debug is True

    def test_DEBUGにfalse以外の文字列を書いてもFalseになる(self) -> None:
        env = {"DEBUG": "enabled", "DATABASE_URL": "sqlite://"}

        assert settings_from_env(env).debug is False

    def test_必須の項目が無ければSettingsErrorになる(self) -> None:
        with pytest.raises(SettingsError, match="DATABASE_URL"):
            settings_from_env({})

    def test_数値にできない値はSettingsErrorになる(self) -> None:
        with pytest.raises(SettingsError, match="APP_PORT"):
            settings_from_env({"APP_PORT": "abc", "DATABASE_URL": "sqlite://"})


class Test設定の優先順位:
    def test_本物の環境変数はenvファイルより優先される(
        self, write_env: Callable[[str], Path]
    ) -> None:
        os.environ["APP_PORT"] = "7000"

        settings = load_settings(write_env("APP_PORT=9000\nDATABASE_URL=sqlite://\n"))

        assert settings.port == 7000

    def test_envファイルの値は既定値より優先される(
        self, write_env: Callable[[str], Path]
    ) -> None:
        settings = load_settings(write_env("APP_PORT=9000\nDATABASE_URL=sqlite://\n"))

        assert settings.port == 9000

    def test_環境変数にもenvファイルにも無ければ既定値になる(
        self, write_env: Callable[[str], Path]
    ) -> None:
        settings = load_settings(write_env("DATABASE_URL=sqlite://\n"))

        assert settings.port == 8000


class Testenvファイルの読み込み:
    def test_envファイルが無くても環境変数だけで設定を作れる(
        self, tmp_path: Path
    ) -> None:
        os.environ["DATABASE_URL"] = "postgresql://db"

        settings = load_settings(tmp_path / "missing.env")

        assert settings.database_url == "postgresql://db"

    def test_リポジトリのenv_exampleはそのまま読み込める(self) -> None:
        assert load_settings(EXAMPLE).database_url == "sqlite:///sandbox.db"


class Testアプリの入口:
    def test_設定を表示して0を返す(self, capsys: pytest.CaptureFixture[str]) -> None:
        assert main(["--env-file", str(EXAMPLE)]) == 0
        assert "port=8000" in capsys.readouterr().out

    def test_設定が正しくなければエラーを表示して1を返す(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert main(["--env-file", str(tmp_path / "missing.env")]) == 1
        assert "DATABASE_URL が設定されていない" in capsys.readouterr().err
