"""パターンマッチの標準的な使い方: 入力の形で分岐し, 必要な値を同時に取り出す."""

import sys
from dataclasses import dataclass
from typing import assert_never
lazy from collections.abc import Iterable, Iterator, Mapping


@dataclass(frozen=True)
class Add:
    title: str


@dataclass(frozen=True)
class Done:
    number: int


@dataclass(frozen=True)
class ListTodos:
    pass


@dataclass(frozen=True)
class Quit:
    pass


type Command = Add | Done | ListTodos | Quit


class CommandError(ValueError):
    pass


def parse_line(line: str) -> Command:
    """1行のテキストをコマンドにする (例: "add 牛乳を買う")"""
    match line.split():
        # *words で残りの要素をまとめて受け取り, if (ガード) で空でないことを確かめる
        case ["add", *words] if words:
            return Add(" ".join(words))
        # | で別名をまとめる
        case ["done" | "check", number] if number.isdigit():
            return Done(int(number))
        case ["list" | "ls"]:
            return ListTodos()
        case ["quit" | "exit"]:
            return Quit()
        case []:
            msg = "コマンドが空"
            raise CommandError(msg)
        case _:
            msg = f"コマンドの形が正しくない: {line}"
            raise CommandError(msg)


def parse_request(data: Mapping[str, object]) -> Command:
    """JSON から読み込んだ dict をコマンドにする"""
    match data:
        # 書いたキーがあれば一致する. 余分なキーは無視される
        # str(title) は, 値が str のときだけ一致し, その値を title に入れる
        case {"action": "add", "title": str(title)}:
            return Add(title)
        case {"action": "done", "number": int(number)}:
            return Done(number)
        case {"action": "list"}:
            return ListTodos()
        case {"action": "quit"}:
            return Quit()
        case _:
            msg = f"リクエストの形が正しくない: {data}"
            raise CommandError(msg)


@dataclass
class Todo:
    title: str
    done: bool = False


def execute(command: Command, todos: list[Todo]) -> str:
    """コマンドを実行し, 表示するメッセージを返す"""
    match command:
        # クラスパターン. dataclass は __match_args__ を作るので, 位置でも取り出せる
        case Add(title):
            todos.append(Todo(title))
            return f"追加した: {title}"
        case Done(number) if 1 <= number <= len(todos):
            todos[number - 1].done = True
            return f"完了にした: {todos[number - 1].title}"
        case Done(number):
            msg = f"番号が範囲外: {number}"
            raise CommandError(msg)
        case ListTodos():
            lines = [
                f"{i}. [{'x' if todo.done else ' '}] {todo.title}"
                for i, todo in enumerate(todos, start=1)
            ]
            return "\n".join(lines) or "(なし)"
        case Quit():
            return "終了する"
        case _:
            # すべての種類を処理していれば, ここに来る値の型は Never になる
            # Command に種類を足して case を書き忘れると, mypy がエラーにする
            assert_never(command)


def run(lines: Iterable[str], todos: list[Todo]) -> Iterator[str]:
    """入力を1行ずつ実行し, メッセージを返す. quit で止まる"""
    for line in lines:
        try:
            command = parse_line(line)
            yield execute(command, todos)
        except CommandError as error:
            yield f"エラー: {error}"
            continue
        if isinstance(command, Quit):
            return


def main() -> int:
    for message in run(sys.stdin, []):
        print(message)
    return 0


if __name__ == "__main__":
    sys.exit(main())
