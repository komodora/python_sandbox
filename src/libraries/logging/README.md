# logging

https://docs.python.org/ja/3/library/logging.html

## 概要

logging は, アプリケーションのログを出力するための標準ライブラリ.
ロガーがログを受け取り, ハンドラが出力先へ, フォーマッタが出力の形式へ変換する.

```python
logger = logging.getLogger(__name__)
logger.info("user=%s", user_id)
```

## 目的

- 重要度 (レベル) ごとにログを分け, 環境に応じて出力するログを絞り込む
- 出力先 (標準エラー, ファイルなど) と形式を, ログを書くコードから切り離して設定する
- モジュールごとのロガーを親子関係で束ね, まとめて設定する

## 主な特徴

- `getLogger` は同じ名前なら同じロガーを返す. `__name__` を名前にするのが慣例
- ドット区切りの名前で親子関係ができ, レベルを設定しないロガーは親のレベルを引き継ぐ
- ログはロガーのレベルとハンドラのレベルの両方で絞り込まれる
- 子ロガーのログは親ロガーのハンドラにも伝わる. `propagate = False` で止められる
- 引数は `%s` 形式で渡す. 出力されないレベルなら文字列化も行われないため, f-string より無駄が少ない
- `exception()` は `except` の中で使い, 例外のトレースバックも出力する
- pytest では `caplog` フィクスチャでログを記録して確かめられる

## 基本的な書き方

ログを出す側とログを設定する側で, 書くことを分ける.

| | ログを出す側 (各モジュール) | ログを設定する側 (アプリの入口) |
|---|---|---|
| 例 | `order_service.py` | `logging_app.py` |
| ロガー | `logger = logging.getLogger(__name__)` | 設定はルートロガーに対して行う |
| 書くこと | `logger.info("...: %s", value)` でログを出すだけ | 設定ファイルを `logging.config.dictConfig` で1回だけ読み込む |
| 書かないこと | ハンドラ, フォーマッタ, レベルの設定 | 個々のログの出力 |

ログを出す側で出力先を決めないことで, 同じモジュールを使うアプリごとに出力先や形式を変えられる.
各モジュールのログは親であるルートロガーに伝わるため, 入口での設定がすべてのモジュールに効く.

レベルは以下のように使い分ける.

- `debug`: 調査のときだけ見たい処理の詳細
- `info`: 正常に終わった処理の結果
- `warning`: 想定内の失敗や, 処理は続けられるが注意が要る状態
- `error`: 処理を続けられない失敗. `except` の中では `exception()` を使い, トレースバックも残す

## 設定ファイルへの外出し

出力先, 形式, レベルは設定ファイル (`logging.toml`) に書き, コードを変えずに環境ごとに切り替えられるようにする.

- `logging.config.dictConfig` に dict を渡して設定する. TOML は標準ライブラリの `tomllib` で dict にできる
- INI 形式を読む `logging.config.fileConfig` もあるが, 書ける設定に制限がある古い方式
- `disable_existing_loggers` は既定で true. true のままだと, 読み込む前に作られた各モジュールのロガーが無効になり, ログが出なくなるため false にする
- `[loggers.<ロガー名>]` のセクションで, モジュールごとにレベルを変えられる
- 小さなスクリプトなら, 設定ファイルを使わず `logging.basicConfig(level=..., format=...)` で済ませてもよい

## ファイル構成

- `order_service.py`: ログを出す側の例. 注文を処理し, 結果に応じたレベルでログを出す
- `logging_app.py`: ログを設定する側の例. 入口で `logging.toml` を読み込んで設定し, `order_service` を呼び出す
- `logging.toml`: ログの設定ファイル. `dictConfig` のスキーマに沿って書く
- `test_order_service.py`, `test_logging_app.py`: 上の2つのテスト. ロガー名やレベルの使い分け, 設定の効き方を確かめる
- `test_logging.py`: 上の例では表れない logging の仕組み (ロガーの親子関係, ハンドラのレベル, 伝播の止め方など) を確かめる学習用テスト

## 実行

```
# サンプルの実行. -v を付けると DEBUG も出る. --config で別の設定ファイルを使える
uv run python src/libraries/logging/logging_app.py

# テストの実行
uv run pytest src/libraries/logging -v
```
