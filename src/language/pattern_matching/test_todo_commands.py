import io

import pytest
from todo_commands import (
    Add,
    CommandError,
    Done,
    ListTodos,
    Todo,
    execute,
    main,
    parse_line,
    parse_request,
    run,
)


class Testテキストの解析:
    def test_addは残りの単語をすべてタイトルにする(self) -> None:
        assert parse_line("add 牛乳 を 買う") == Add("牛乳 を 買う")

    @pytest.mark.parametrize("line", ["list", "ls"])
    def test_別名でも同じコマンドになる(self, line: str) -> None:
        assert parse_line(line) == ListTodos()

    def test_doneは番号を数値にする(self) -> None:
        assert parse_line("done 2") == Done(2)

    @pytest.mark.parametrize("line", ["done two", "add", "done 1 2", "delete 1", ""])
    def test_形が合わない入力はエラーになる(self, line: str) -> None:
        with pytest.raises(CommandError):
            parse_line(line)


class Test辞書の解析:
    def test_必要なキーがあれば余分なキーは無視される(self) -> None:
        request = {"action": "add", "title": "牛乳を買う", "user": "alice"}

        assert parse_request(request) == Add("牛乳を買う")

    def test_値の型が違えばエラーになる(self) -> None:
        with pytest.raises(CommandError):
            parse_request({"action": "done", "number": "1"})


class Testコマンドの実行:
    def test_追加したものを一覧に表示する(self) -> None:
        todos: list[Todo] = []
        execute(Add("牛乳を買う"), todos)
        execute(Add("本を返す"), todos)
        execute(Done(2), todos)

        assert execute(ListTodos(), todos) == "1. [ ] 牛乳を買う\n2. [x] 本を返す"

    def test_範囲外の番号はエラーになる(self) -> None:
        with pytest.raises(CommandError, match="番号が範囲外: 1"):
            execute(Done(1), [])


class Test対話の実行:
    def test_エラーがあっても続け_quitで止まる(self) -> None:
        lines = ["add 牛乳を買う", "done 5", "quit", "add 実行されない"]

        assert list(run(lines, [])) == [
            "追加した: 牛乳を買う",
            "エラー: 番号が範囲外: 5",
            "終了する",
        ]

    def test_mainは標準入力を読んで結果を表示する(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        monkeypatch.setattr("sys.stdin", io.StringIO("add 牛乳を買う\nls\nexit\n"))

        assert main() == 0
        assert (
            capsys.readouterr().out
            == "追加した: 牛乳を買う\n1. [ ] 牛乳を買う\n終了する\n"
        )
