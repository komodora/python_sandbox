# テストツール

## 概要

Python のテストに使うツールをまとめたディレクトリ.
テストを書く道具として pytest と unittest を, テストの網羅度を測る道具として coverage を扱う.

## 目的

- テストの書き方と実行方法を, ツールごとに比べられるようにする
- このリポジトリの学習用テストを支える仕組みを理解する

## 主な特徴

| ツール | 種類 | 特徴 |
|---|---|---|
| [pytest](pytest/README.md) | 外部ライブラリ | 関数と `assert` でテストを書ける. fixture で前処理と後処理を共有する. このリポジトリの学習用テストはすべて pytest で書いている |
| [unittest](unittest/README.md) | 標準ライブラリ | `TestCase` のサブクラスとメソッドでテストを書く. `assertEqual` などの専用メソッドで検証する. pytest からも実行できる |
| [coverage](coverage/README.md) | 外部ライブラリ | テストで実行された行と分岐を計測する. pytest-cov 経由で `task coverage` から使う |

## 実行

```
uv run pytest src/libraries/test -v
```
