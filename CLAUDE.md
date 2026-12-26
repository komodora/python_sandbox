# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## リポジトリの性質

Python の言語機能, ライブラリ, 設計手法を小さく動くコードで試す個人の学習用リポジトリ. プロダクトコードではないので, 動作の確認と理解のしやすさを優先する.

## コマンド

ツールは mise (`mise.toml`) で入れ, Python 3.15 と uv, Task を揃える.

```
mise install && uv sync            # 環境構築
task check                         # lint → 型チェック → テスト
task lint | task typecheck | task test | task format
uv run pytest src/language/frozendict -v                                   # ディレクトリ単位
uv run pytest "src/language/frozendict/test_frozendict.py::Test浅い不変性"   # クラス単位
uv run python src/design_patterns/event/main.py                            # サンプルの実行
```

## 構成

- `src/` 配下の各トピック (例: `src/language/frozendict/`) は独立したディレクトリで, `__init__.py` を持たない. モジュール間は `from event import Event` のように同じディレクトリの兄弟を直接 import する
  - pytest は既定の prepend モードで各テストファイルのディレクトリを `sys.path` に入れる. そのためテストファイル名はリポジトリ全体で一意にする (`test_main.py` のような共通名は衝突する)
- 分類: `src/language` (構文・組み込み型), `src/libraries` (標準・外部ライブラリ), `src/design_patterns`, `src/implementations` (認可モデルなどの自作実装)
- トピックを追加したら, トップの `README.md` の対応する一覧にリンクを足す

## 学習用テスト

動作確認は print ではなく学習用テスト (t-wada の learning test の考え方) で保証する.

- テスト名は仕様を日本語で書く (`def test_最初に使うまでモジュールは読み込まれない`).
- まとまりはクラスで分ける (`class Test浅い不変性`)
- グローバルな状態を変える機能 (lazy import など) は, テストの順序に依存しないよう fixture で `sys.modules` などを毎回元に戻す
