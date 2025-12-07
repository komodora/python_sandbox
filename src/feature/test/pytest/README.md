# [pytest](https://docs.pytest.org/en/stable/)

## テストの書き方

- ファイルは`test_*.py` か `*_test.py`
- テストメソッド名は`test_*`にする
- テストケースをまとめる場合, クラス名のプレフィックスを`Test`にする
  - サブクラスなども自由に作れる. クラス名とメソッド名だけルールに従う

## fixture

- テストの前処理や後処理を書いておける
- スコープを決めることができ、小さい順に`function`, `class`, `module`, `session`となる
- `autouse`属性をつけると、テストメソッドの引数に渡さなくても暗黙的に実行される


## conftest.py

- 置いてあるディレクトリ以下で、conftestに書いてあるfixtureを呼び出せる
- fixtureはimportなしで使える