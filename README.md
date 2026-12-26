# python_sandbox

## 環境

- ツールのバージョン管理: [mise](https://mise.jdx.dev/)
- パッケージマネージャ: [uv](https://docs.astral.sh/uv/)
- タスクランナー: [Poe the Poet](https://poethepoet.natn.io/)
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

## 機能一覧

- [argparse](src/libraries/argparse/README.md)