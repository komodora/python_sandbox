"""python-dotenv の標準的な使い方: .env を読み込み, 環境変数から型付きの設定を作る."""

import argparse
import os
import sys
from dataclasses import dataclass
from pathlib import Path
lazy from collections.abc import Mapping, Sequence

from dotenv import load_dotenv

DEFAULT_ENV_FILE = Path(__file__).with_name(".env")
TRUE_VALUES = {"1", "true", "yes", "on"}


class SettingsError(Exception):
    pass


@dataclass(frozen=True)
class Settings:
    app_name: str
    port: int
    debug: bool
    database_url: str


def settings_from_env(env: Mapping[str, str]) -> Settings:
    """環境変数から設定を作る. 値はすべて文字列なので, ここで型に変換する"""
    try:
        database_url = env["DATABASE_URL"]
    except KeyError:
        msg = "DATABASE_URL が設定されていない"
        raise SettingsError(msg) from None

    port = env.get("APP_PORT", "8000")
    if not port.isdigit():
        msg = f"APP_PORT は数値にする: {port}"
        raise SettingsError(msg)

    return Settings(
        app_name=env.get("APP_NAME", "sandbox"),
        port=int(port),
        debug=env.get("DEBUG", "false").lower() in TRUE_VALUES,
        database_url=database_url,
    )


def load_settings(env_file: Path = DEFAULT_ENV_FILE) -> Settings:
    """.env を環境変数に読み込んで設定を作る. 本物の環境変数があればそちらが優先"""
    load_dotenv(env_file)
    return settings_from_env(os.environ)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--env-file", type=Path, default=DEFAULT_ENV_FILE, help="読み込む .env"
    )
    args = parser.parse_args(argv)

    try:
        settings = load_settings(args.env_file)
    except SettingsError as e:
        print(f"設定が正しくない: {e}", file=sys.stderr)
        return 1

    print(settings)
    return 0


if __name__ == "__main__":
    sys.exit(main())
