# coverage

https://coverage.readthedocs.io/ / https://pytest-cov.readthedocs.io/

## 概要

coverage.py は, テストの実行中にどの行と分岐が実行されたかを計測するツール.
pytest-cov は coverage.py を pytest から使うためのプラグイン.
このリポジトリでは `task coverage` で, リポジトリ全体のカバレッジを計測する.

```
task coverage
```

## 目的

- テストで一度も実行されていないコードを見つける
- 条件分岐のうち, 片方の結果しか試していない箇所を見つける

## 主な特徴

- 行カバレッジは各行が実行されたかを, 分岐カバレッジは各分岐の両方向に進んだかを計測する. 全行を実行していても, 分岐を片方しか通っていなければ100%にならない
- 設定は `pyproject.toml` の `[tool.coverage.*]` に書く. このリポジトリでは以下の設定にしている
  - `source = ["src"]`: `src` 配下だけを計測する
  - `branch = true`: 分岐カバレッジも計測する
  - `omit`: テストコード自身は計測の対象から外す
  - `show_missing`, `skip_covered`: 実行されなかった箇所を表示し, 100%のファイルは省略する
- `uv run pytest --cov --cov-report=html` で `htmlcov/` に HTML のレポートを出力できる
- カバレッジはテストの網羅度の目安で, 100%でも正しさは保証されない

## レポートの読み方

```
Name                                       Stmts   Miss Branch BrPart  Cover   Missing
--------------------------------------------------------------------------------------
src/design_patterns/event/inventory.py        31      0      8      1    97%   20->16
```

- `Stmts`, `Miss`: 実行できる行の数と, 実行されなかった行の数
- `Branch`, `BrPart`: 分岐の数と, 片方にしか進まなかった分岐の数
- `Missing`: 実行されなかった行の番号. `20->16` は「20行目から16行目へ進む分岐が一度も起きていない」という意味
  - この例では, `elif` の条件が偽になる (追加でも削除でもないイベントが来る) 場合を試していない

## ファイル構成

設定は `pyproject.toml` と `Taskfile.yml` にあるため, このディレクトリには README のみを置く.
