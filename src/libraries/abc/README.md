# abc

https://docs.python.org/ja/3/library/abc.html

## 概要

abc は, 抽象基底クラス (ABC) を定義するための標準ライブラリ.
`ABC` を継承し, 実装を強制したいメソッドに `@abstractmethod` を付ける.

```python
class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...
```

## 目的

- サブクラスが実装すべきメソッドを明示し, 実装し忘れをインスタンス化の時点で検出する
- 共通の処理を抽象クラスの具象メソッドにまとめ, サブクラスで再利用する
- 継承関係の無いクラスも, 同じ種類のものとして `isinstance` で判定できるようにする

## 主な特徴

- 抽象メソッドが1つでも残っているクラスは, インスタンス化すると `TypeError` になる
- `@property` と組み合わせると, 抽象プロパティも定義できる
- `register` で登録したクラスは, 継承していなくてもサブクラスとみなされる (仮想サブクラス). ただし抽象メソッドの実装は確かめられず, 具象メソッドも受け継がない
- `collections.abc` の `Sized` や `Iterable` などは, 必要なメソッドを持っていれば登録しなくても当てはまる
- 継承を使わずにメソッドの有無だけで型を表したい場合は, `typing.Protocol` も選択肢になる

## 標準的な書き方

`exporters.py` は, 行のデータを CSV や JSON のファイルに書き出す例.

- 抽象クラス `Exporter` には, 形式ごとに違う部分 (`serialize`, `extension`) を抽象メソッドとして, 共通の手順 (`export`) を具象メソッドとして書く
- サブクラス `CsvExporter`, `JsonExporter` は抽象メソッドだけを実装する. 新しい形式を足すときも, 共通の手順には手を入れない
- 呼び出す側 (`export_all`) は抽象クラスだけに依存し, 具体的な形式を知らない

## ファイル構成

- `exporters.py`: 標準的な書き方の例
- `test_exporters.py`: `exporters.py` のテスト. 抽象クラスとしての制約や, 共通の手順にサブクラスが乗ることを確かめる
- `test_abc.py`: 抽象クラス, 仮想サブクラス, `collections.abc` の判定を確かめる学習用テスト

## 実行

```
# サンプルの実行. 引数のディレクトリに fruits.csv と fruits.json を書き出す
uv run python src/libraries/abc/exporters.py <ディレクトリ>

# テストの実行
uv run pytest src/libraries/abc -v
```
