# contextvars

https://docs.python.org/ja/3/library/contextvars.html

## 概要

contextvars は, 実行の文脈 (コンテキスト) ごとに別の値を持つ変数を扱う標準ライブラリ.
asyncio のタスクごとに値が分かれるため, スレッドローカル変数の代わりに使える.

```python
request_id: ContextVar[str] = ContextVar("request_id", default="-")

token = request_id.set("req-1")
request_id.get()  # "req-1"
request_id.reset(token)
```

## 目的

- リクエスト ID やログインユーザーのように, 処理全体で参照する値を引数で受け渡さずに済ませる
- 並行に動く asyncio のタスクの間で, 値が混ざらないようにする

## 主な特徴

- `ContextVar` はモジュールの最上位で作る. 値はコンテキストごとに持つ
- `set` は元に戻すためのトークンを返し, `reset(token)` で `set` の前の値に戻る
- asyncio のタスクは, 作った時点のコンテキストの複製で動く. 子タスクは呼び出し元の値を読めるが, 子タスクで変えた値は呼び出し元に伝わらない

## 標準的な書き方

`request_context.py` は, Web サーバーのようにリクエストを並行に処理し, ログにリクエスト ID を付ける例.

- `request_scope` は `set` と `reset` を対にしたコンテキストマネージャ. `with` を抜けると, 例外が起きても元の値に戻る
- `RequestIdFilter` は logging のフィルタで, ログに現在のリクエスト ID を付ける. 奥で呼ばれる関数 (`load_user`) は ID を引数で受け取らない
- フィルタはロガーではなくハンドラに付け, どのモジュールのログにも ID が付くようにする

## ファイル構成

- `request_context.py`: 標準的な書き方の例
- `test_request_context.py`: `request_context.py` のテスト. スコープを抜けると値が戻ること, 子タスクへの引き継ぎ, 並行に処理しても ID が混ざらないことを確かめる

## 実行

```
# サンプルの実行. 2つのリクエストを並行に処理し, ID 付きのログを出す
uv run python src/libraries/contextvars/request_context.py

# テストの実行
uv run pytest src/libraries/contextvars -v
```
