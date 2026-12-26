# frozendict

https://peps.python.org/pep-0814/

## 概要

frozendict は, Python 3.15 で追加された変更できない辞書の組み込み型.
あわせて, 似た役割を持つ `types.MappingProxyType` と `frozenset` も扱う.

```python
config = frozendict(host="localhost", port=8080)
```

## 目的

- 設定値や定数など, 作った後に変わってはいけない辞書を表す
- 辞書を dict のキーや set の要素, `functools.cache` の引数として使う
- 関数に渡した辞書が呼び出し先で書き換えられる心配をなくす

## 主な特徴

### frozendict

- 要素の追加, 変更, 削除はできない. 変更したいときは `|` で新しい frozendict を作る
- キーと値がすべてハッシュ可能なら, frozendict 自身もハッシュ可能になる
- 等しさは要素の順序に依存しない. 同じ内容の dict とも等しい
- dict のサブクラスではない. 読み取りだけなら `collections.abc.Mapping` として扱える
- 不変性は浅い. 値にリストを入れると, そのリストは変更できてしまい, ハッシュもできなくなる

### MappingProxyType との違い

`types.MappingProxyType` は, 既存の dict を読み取り専用で見せる「見え方」.

| | frozendict | MappingProxyType |
|---|---|---|
| 中身 | 作成時のコピー | 元の dict そのもの |
| 元の dict を変更したとき | 影響を受けない | 変更が見える |
| ハッシュ | 可能 (要素がハッシュ可能なら) | 不可能 |
| 主な用途 | 値として不変な辞書を扱う | 内部の dict を外部に読み取り専用で公開する |

### frozenset

- set の不変版. frozendict と同じくハッシュ可能
- 集合演算は新しい frozenset を返す. `add` などの変更メソッドは無い
- 権限の組み合わせなど, 集合を dict のキーにしたいときに使う

## ファイル構成

- `test_frozendict.py`: frozendict の基本, ハッシュ可能であることの利点, 浅い不変性, MappingProxyType と frozenset との違いを確かめる学習用テスト

## 実行

```
uv run pytest src/language/frozendict -v
```
