# python-dotenv

https://github.com/theskumar/python-dotenv

## 概要

python-dotenv は, `.env` ファイルに書いた設定を環境変数として読み込む外部ライブラリ.
秘密情報や環境ごとの設定をコードから切り離し, 開発環境では `.env` から, 本番環境では本物の環境変数から読む構成を作れる.

```python
load_dotenv()
database_url = os.environ["DATABASE_URL"]
```

## 目的

- 開発環境で必要な環境変数を, 1つのファイルにまとめて管理する
- 設定値をコードに直接書かず, 環境ごとに差し替えられるようにする

## 主な特徴

- `load_dotenv` は `.env` の値を `os.environ` に読み込む. 既にある環境変数は上書きしないため, 本番環境の値が優先される. 上書きするには `override=True` を付ける
- `dotenv_values` は環境変数に触れず, 値を dict として返す
- 値はすべて文字列になる. 数値や真偽値への変換は呼び出し側で行う
- `#` から始まる行と行末のコメントは無視される. 空白を含む値は引用符で囲む
- `${VAR}` で他の変数を展開できる. 同じファイルに無ければ環境変数から, どこにも無ければ空文字に展開される
- ファイルが無くてもエラーにならない

## 標準的な書き方

`app_settings.py` は, `.env` からアプリの設定を読み込む例.

- `.env` はアプリの入口で1回だけ `load_dotenv` で読み込む. 本物の環境変数が優先されるため, 本番環境では `.env` を置かずに環境変数で設定できる
- 設定は環境変数 (`os.environ`) から読み, 文字列から型に変換して dataclass にまとめる. 以降のコードは環境変数を直接読まない
- 変換を `settings_from_env` に分け, 環境変数の代わりに dict を渡してテストできるようにする
- 必須の項目が無いときや, 型に変換できないときは, 起動の時点でエラーにする
- 実際の値を書いた `.env` は Git に含めず, 項目の一覧として `.env.example` を置く

## ファイル構成

- `app_settings.py`: 標準的な書き方の例
- `.env.example`: 設定項目の一覧. コピーして `.env` を作る
- `test_app_settings.py`: `app_settings.py` のテスト. 設定の優先順位 (環境変数, `.env`, 既定値), 型の変換, 設定の誤りの扱いを確かめる
- `test_dotenv.py`: 環境変数への読み込み, ファイルの書き方, 変数の展開を確かめる学習用テスト

## 実行

```
# サンプルの実行
cp src/libraries/dotenv/.env.example src/libraries/dotenv/.env
uv run python src/libraries/dotenv/app_settings.py

# テストの実行
uv run pytest src/libraries/dotenv -v
```
