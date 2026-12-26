# typing.Protocol

https://docs.python.org/ja/3/library/typing.html#typing.Protocol

## 概要

`typing.Protocol` は, 持っているメソッドの形で型を表すための仕組み (構造的部分型).
クラスが Protocol を継承していなくても, 必要なメソッドを同じ形で持っていれば, その型として扱われる.

```python
class Notifier(Protocol):
    def notify(self, message: str) -> None: ...
```

## 目的

- 使う側が必要とするメソッドだけを型として宣言し, 実装クラスとの結び付きを弱める
- 自分で変更できないクラス (標準ライブラリや外部ライブラリ) も, 形が合えばそのまま受け取る
- テスト用の偽物を, 継承なしの小さなクラスで用意できるようにする

## 主な特徴

- 形が合っているかを確かめるのは mypy などの型チェッカー. 実行時には何も確かめない
- abc の抽象クラスは継承を求め, 実装し忘れをインスタンス化の時点で検出する. Protocol は継承を求めず, 型チェックの時点で検出する
- `@runtime_checkable` を付けると `isinstance` で判定できるが, メソッドの有無しか見ない

## 標準的な書き方

`price_alerts.py` は, 株価が上限を超えたら通知する例.

- Protocol (`PriceSource`, `Notifier`) は, 実装する側ではなく使う側 (`check_prices`) の近くに置き, 必要なメソッドだけを書く
- 実装クラス (`FixedPrices`, `ConsoleNotifier`) は Protocol を継承しない
- テストでは, `notify` を持つだけの偽物 (`RecordingNotifier`) を渡して, 通知の内容を確かめる

## ファイル構成

- `price_alerts.py`: 標準的な書き方の例
- `test_price_alerts.py`: `price_alerts.py` のテスト. 偽物を渡して振る舞いを確かめるほか, mypy の API で, メソッドの形が合わなければ型チェックでエラーになることを確かめる

## 実行

```
# サンプルの実行. 上限を超えた銘柄を表示する
uv run python src/libraries/protocol/price_alerts.py

# テストの実行
uv run pytest src/libraries/protocol -v
```
