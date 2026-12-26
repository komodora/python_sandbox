# pydantic

https://docs.pydantic.dev/latest/

## 概要

pydantic は, 型ヒントを使ってデータを検証し, 変換する外部ライブラリ.
`BaseModel` を継承したクラスに型付きの項目を書くと, インスタンスを作るときに値が検証される.

```python
class User(BaseModel):
    name: str
    age: int


User(name="Alice", age="30")  # age は 30 (int) に変換される
```

## 目的

- API のリクエストや設定ファイルなど, 外から入ってくるデータを型に沿って検証する
- 検証に失敗した理由を, 項目ごとのエラーとして受け取る
- モデルと dict や JSON との相互変換を簡単にする

## 主な特徴

- 既定では型を変換する (lax モード). 数字の文字列は int に, 小数部が0の float も int になるが, 数値は str に変換されない
- `strict=True` にすると型の変換を行わない
- `ValidationError` はすべての項目のエラーをまとめて持ち, 各エラーは種類 (`type`) と場所 (`loc`) を持つ
- `Field` で範囲や長さの制約を, `field_validator` で独自の検証や正規化を書ける
- ミュータブルな既定値はインスタンスごとにコピーされる. dataclass のように `default_factory` を使わなくてもよい
- 定義していない項目は既定では無視される. `extra="forbid"` でエラーにできる
- 属性への代入は既定では検証されない. `frozen=True` で代入自体を禁止できる
- `model_dump` と `model_dump_json` で変換し, `model_validate` と `model_validate_json` で作る

## ファイル構成

- `test_pydantic.py`: 型の変換, 検証エラー, 制約, 独自の検証, モデルの性質, 変換を確かめる学習用テスト

## 実行

```
uv run pytest src/libraries/pydantic -v
```
