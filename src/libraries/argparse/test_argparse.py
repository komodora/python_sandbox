import argparse

import pytest


@pytest.fixture
def parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ProgramName")
    parser.add_argument("input_filename")
    parser.add_argument("output_filename")
    parser.add_argument("-v", "--verbose", action="store_true")
    parser.add_argument("-f", "--false", action="store_false")
    return parser


class Test位置引数:
    def test_追加した順番に値が割り当てられる(
        self, parser: argparse.ArgumentParser
    ) -> None:
        args = parser.parse_args(["in.txt", "out.txt"])

        assert args.input_filename == "in.txt"
        assert args.output_filename == "out.txt"

    def test_足りないとエラーで終了する(
        self, parser: argparse.ArgumentParser, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as exc_info:
            parser.parse_args(["in.txt"])

        assert exc_info.value.code == 2
        assert "the following arguments are required: output_filename" in (
            capsys.readouterr().err
        )


class Testフラグ:
    def test_store_trueは渡すとTrueになる(
        self, parser: argparse.ArgumentParser
    ) -> None:
        args = parser.parse_args(["in.txt", "out.txt", "-v"])

        assert args.verbose is True

    def test_store_trueは渡さないとFalseになる(
        self, parser: argparse.ArgumentParser
    ) -> None:
        args = parser.parse_args(["in.txt", "out.txt"])

        assert args.verbose is False

    def test_store_falseは渡すとFalseになる(
        self, parser: argparse.ArgumentParser
    ) -> None:
        args = parser.parse_args(["in.txt", "out.txt", "-f"])

        assert args.false is False

    def test_store_falseは渡さないとTrueになる(
        self, parser: argparse.ArgumentParser
    ) -> None:
        args = parser.parse_args(["in.txt", "out.txt"])

        assert args.false is True

    def test_長い名前でも短い名前でも同じ属性に入る(
        self, parser: argparse.ArgumentParser
    ) -> None:
        short = parser.parse_args(["in.txt", "out.txt", "-v"])
        long = parser.parse_args(["in.txt", "out.txt", "--verbose"])

        assert short.verbose == long.verbose

    def test_位置引数の前にも書ける(self, parser: argparse.ArgumentParser) -> None:
        args = parser.parse_args(["-v", "in.txt", "out.txt"])

        assert args.verbose is True
        assert args.input_filename == "in.txt"

    def test_定義していないオプションはエラーで終了する(
        self, parser: argparse.ArgumentParser
    ) -> None:
        with pytest.raises(SystemExit):
            parser.parse_args(["in.txt", "out.txt", "--unknown"])
