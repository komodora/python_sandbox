# レジストリパターン (Registry Pattern)

## 概要

レジストリパターンは、実行時に動的にオブジェクトや関数を登録・取得できるようにするデザインパターンです。デコレータを使用して、関数を自動的にレジストリに登録し、後からキー（文字列など）を使って取得できるようにします。

## 目的

- **動的な登録**: 実行時に新しいハンドラーや処理を追加可能
- **疎結合**: 呼び出し側は具体的な実装を知る必要がない
- **拡張性**: 新しい形式や処理を追加する際に、既存のコードを変更する必要がない
- **一箇所での管理**: すべてのハンドラーが一つのレジストリで管理される

## 実装の説明

### 主要なコンポーネント

1. **レジストリ (`_registry`)**: キーとハンドラー関数のマッピングを保持する辞書
2. **デコレータ (`register_handler`)**: 関数をレジストリに自動登録するデコレータ
3. **取得関数 (`get_handler`)**: キーに基づいてハンドラーを取得する関数


## 使用例

### 基本的な使い方

```python
from registry import Data, get_handler, register_handler


# ハンドラーを登録
@register_handler("pdf")
def export_pdf(data: Data) -> None:
    print(f"Exporting PDF: {data}")


@register_handler("json")
def export_json(data: Data) -> None:
    print(f"Exporting JSON: {data}")


# ハンドラーを取得して使用
def export_data(data: Data, format: str) -> None:
    handler = get_handler(format)
    handler(data)
```

### 実行例

```python
sample_data = {"name": "John Doe", "age": 30}
export_data(sample_data, "pdf")  # "Exporting PDF: ..." を出力
export_data(sample_data, "json")  # "Exporting JSON: ..." を出力
```

