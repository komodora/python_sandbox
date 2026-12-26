# lazy import

https://peps.python.org/pep-0810/

## 概要

lazy import は, Python 3.15 で追加された遅延読み込みの構文.
`import` 文の前に `lazy` を付けると, その名前が最初に使われるまでモジュールの読み込みが遅れる.

```python
lazy import json
lazy from pathlib import Path
```

## 目的

- 起動時間を短くする. 使われない可能性のある重いモジュールの読み込みを省ける
- 型注釈でしか使わない import を, `if TYPE_CHECKING:` ブロックを使わずに書く
- 循環 import を避ける. 読み込みが実際に使うときまで遅れるため, 定義前の参照が起きにくい

## 主な特徴

- `lazy import` の時点では, 名前に `lazy_import` 型の代理オブジェクトが束縛される
- 名前を最初に使った時点でモジュールが読み込まれ, 名前が本物のオブジェクトに置き換わる
- 存在しないモジュールの `ImportError` も, 最初に使うときまで遅れる
- 書けるのはモジュールの最上位のみ. 関数, クラス, `try` の中では `SyntaxError` になる
- `from ... import *` と `from __future__ import ...` には付けられない
- `-X lazy_imports` オプションや `PYTHON_LAZY_IMPORTS` 環境変数で, 全体の挙動を切り替えられる

## ファイル構成

- `test_lazy_import.py`: 読み込みとエラーが遅れる様子, 書ける場所の制限を確かめる学習用テスト
- `sample_module.py`: テストで遅延読み込みの対象にするモジュール

## 実行

```
uv run pytest src/language/lazy_import -v
```
