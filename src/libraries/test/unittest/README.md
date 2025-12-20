# [unittest](https://docs.python.org/3.13/library/unittest.html)

## 実行

```python
# 直接実行する場合
uv run python test.py
# or
# テストディスカバリを使った場合
uv run python -m unittest discover
```

## 使い方

- テストケースは`unittest.TestCase`のサブクラスとして作成する
- テストメソッドは`test`で始まらなければいけない

### [setUp, tearDown](https://docs.python.org/3.13/library/unittest.html#basic-example)

各テストメソッドの実行前、実行後に必ず実行するメソッドを定義できる
テストクラスの実行前、実行後に実行するメソッドも定義できる

### [skip](https://docs.python.org/3.13/library/unittest.html#skipping-tests-and-expected-failures)

skipデコレータを使うことで、特定のテストをスキップさせることができる

### [patch](https://docs.python.org/ja/3.13/library/unittest.mock.html#patch)

あるオブジェクトや関数を「テスト中だけ仮のもの」にすり替える方法