# pattern matching

https://peps.python.org/pep-0636/

## 概要

パターンマッチは, Python 3.10 で追加された `match` 文による分岐.
値の形 (シーケンス, 辞書, クラス) で分岐し, 一致した部分の値を同時に変数に取り出す.

```python
match line.split():
    case ["add", *words] if words:
        return Add(" ".join(words))
    case ["list" | "ls"]:
        return ListTodos()
```

## 目的

- `if` と `isinstance`, 添字アクセスの組み合わせを, データの形を書くだけで表す
- コマンドの解析や JSON の検証のように, 入力の形ごとに処理を分ける
- 取りうる種類をすべて処理しているかを, 型チェッカーで確かめる

## 主な特徴

- シーケンスパターン (`["add", *words]`) は要素の数と値で一致し, `*` で残りをまとめて受け取る. 文字列はシーケンスとして扱われない
- 辞書パターン (`{"action": "add"}`) は書いたキーがあれば一致し, 余分なキーは無視される
- クラスパターン (`Add(title)`, `str(title)`) は `isinstance` の判定と値の取り出しを同時に行う. 位置で取り出すには `__match_args__` が要るが, dataclass は自動で作る
- `|` で複数のパターンをまとめ, `if` (ガード) で追加の条件を付ける
- `case NAME:` のように素の名前を書くと, 比較ではなく代入 (キャプチャ) になり, 何にでも一致する. 定数と比べるときは `Color.RED` のようにドット付きの名前を使う
- 上から順に試し, 最初に一致した `case` だけを実行する

## 標準的な書き方

`todo_commands.py` は, テキストのコマンドで ToDo を操作する例.

- `parse_line` は, 入力を単語に分けてシーケンスパターンで解析する
- `parse_request` は, JSON から読み込んだ dict を辞書パターンで解析する. `str(title)` のように型も同時に確かめる
- `execute` は, コマンドの dataclass をクラスパターンで分岐する. 最後の `case _` で `assert_never` を呼び, `Command` に種類を足して `case` を書き忘れると mypy がエラーにする

## ファイル構成

- `todo_commands.py`: 標準的な書き方の例
- `test_todo_commands.py`: `todo_commands.py` のテスト. 各パターンでの解析, 形が合わない入力の扱い, コマンドの実行を確かめる

## 実行

```
# サンプルの実行. 標準入力からコマンドを読む (add <タイトル>, done <番号>, list, quit)
uv run python src/language/pattern_matching/todo_commands.py

# テストの実行
uv run pytest src/language/pattern_matching -v
```
