# python_sandbox

## 目的

Python の言語機能, ライブラリ, 設計手法などを, 小さく動くコードで試して理解するための個人の学習用リポジトリ.
各トピックはディレクトリごとに独立しており, 実行できるサンプルと, 要点をまとめた README を置く.
理解した挙動は学習用テストとして書き, Python やライブラリを更新しても挙動が変わっていないことを確かめられるようにする.
プロダクトとして使うコードではないため, 動作の確認と理解のしやすさを優先する.

| ディレクトリ          | 扱う内容                                         |
| --------------------- | ------------------------------------------------ |
| `src/language`        | Python 本体の構文や組み込み型                    |
| `src/libraries`       | 標準ライブラリと外部ライブラリの使い方           |
| `src/design_patterns` | デザインパターンの実装                           |
| `src/implementations` | 認可モデルなど, 特定の仕組みを自分で実装したもの |

## 環境

- ツールのバージョン管理: [mise](https://mise.jdx.dev/)
- パッケージマネージャ: [uv](https://docs.astral.sh/uv/)
- タスクランナー: [Task](https://taskfile.dev/)
- linter, formatter: [ruff](https://docs.astral.sh/ruff/)
- 型チェック: [mypy](https://www.mypy-lang.org/)

## 準備

```
mise install
uv sync
```

## デザインパターン一覧

- [event](src/design_patterns/event/README.md)
- [registry](src/design_patterns/registry/README.md)
- [singleton](src/design_patterns/singleton/README.md)

## 言語機能一覧

- [frozendict](src/language/frozendict/README.md)
- [lazy import](src/language/lazy_import/README.md)
- [pattern matching](src/language/pattern_matching/README.md)

## ライブラリ一覧

- [abc](src/libraries/abc/README.md)
- [argparse](src/libraries/argparse/README.md)
- [contextvars](src/libraries/contextvars/README.md)
- [dotenv](src/libraries/dotenv/README.md)
- [logging](src/libraries/logging/README.md)
- [pathlib](src/libraries/pathlib/README.md)
- [pydantic](src/libraries/pydantic/README.md)
- [test](src/libraries/test/README.md)
- [typing.Protocol](src/libraries/protocol/README.md)

## 実装一覧

- [認可](src/implementations/authorization/README.md)
