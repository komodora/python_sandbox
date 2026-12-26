# pathlib

https://docs.python.org/ja/3/library/pathlib.html

## 概要

pathlib は, ファイルシステムのパスをオブジェクトとして扱う標準ライブラリ.
文字列の連結や `os.path` の関数の代わりに, `Path` のメソッドと演算子でパスを操作する.

```python
config = Path.home() / ".config" / "app.toml"
text = config.read_text(encoding="utf-8")
```

## 目的

- パスの組み立てと分解を, OS ごとの区切り文字を気にせずに書く
- パスの操作とファイルの読み書きを, 1つのオブジェクトにまとめる

## 主な特徴

- `/` 演算子でパスをつなぐ. 絶対パスをつなぐと, それより前の部分は捨てられる
- `name`, `stem`, `suffix`, `parent` などでパスの要素を取り出せる. `suffix` は最後の拡張子だけ
- `with_suffix` や `with_name` は元のパスを変えず, 新しいパスを返す
- `PurePath` はファイルシステムに触れない純粋なパス操作のみ. `Path` はファイル操作もできる
- `Path` を作るだけではファイルは作られない. `mkdir` は `parents` と `exist_ok` で挙動を変えられる
- `glob` は直下だけを, `rglob` はサブディレクトリまで探す

## ファイル構成

- `test_pathlib.py`: パスの組み立て, 要素の取り出し, ファイル操作, 検索を確かめる学習用テスト

## 実行

```
uv run pytest src/libraries/pathlib -v
```
