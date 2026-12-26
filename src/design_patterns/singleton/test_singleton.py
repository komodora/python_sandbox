import threading
import time

import pytest
from singleton import Singleton, ThreadSafeSingleton


@pytest.mark.parametrize("metaclass", [Singleton, ThreadSafeSingleton])
class Test共通の性質:
    # テストごとにクラスを定義し直し, メタクラスが持つインスタンスを共有しない.
    # mypy は変数で渡したメタクラスを解釈できないため, クラス定義ごとに ignore する

    def test_何度呼んでも同じインスタンスが返る(self, metaclass: type) -> None:
        class Config(metaclass=metaclass):  # type: ignore[metaclass]
            pass

        assert Config() is Config()

    def test_initは最初の1回しか呼ばれない(self, metaclass: type) -> None:
        init_calls: list[str] = []

        class Config(metaclass=metaclass):  # type: ignore[metaclass]
            def __init__(self, url: str) -> None:
                init_calls.append(url)

        Config("first")
        Config("second")

        assert init_calls == ["first"]

    def test_2回目以降の引数は無視される(self, metaclass: type) -> None:
        class Config(metaclass=metaclass):  # type: ignore[metaclass]
            def __init__(self, url: str) -> None:
                self.url = url

        Config("first")

        assert Config("second").url == "first"

    def test_クラスが違えば別のインスタンスになる(self, metaclass: type) -> None:
        class Config(metaclass=metaclass):  # type: ignore[metaclass]
            pass

        class Logger(metaclass=metaclass):  # type: ignore[metaclass]
            pass

        assert Config() is not Logger()

    def test_状態を変更するとどこから取得しても変更が見える(
        self, metaclass: type
    ) -> None:
        class Config(metaclass=metaclass):  # type: ignore[metaclass]
            def __init__(self) -> None:
                self.debug = False

        Config().debug = True

        assert Config().debug is True


class Testスレッドセーフなシングルトン:
    def test_複数スレッドから同時に呼んでもインスタンスは1つだけ作られる(
        self,
    ) -> None:
        thread_count = 10
        init_calls: list[int] = []
        instances: list[object] = []
        barrier = threading.Barrier(thread_count)

        class SlowConfig(metaclass=ThreadSafeSingleton):
            def __init__(self) -> None:
                # 初期化中に他のスレッドが割り込む余地を作る
                time.sleep(0.01)
                init_calls.append(threading.get_ident())

        def create() -> None:
            barrier.wait()
            instances.append(SlowConfig())

        threads = [threading.Thread(target=create) for _ in range(thread_count)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        assert len(init_calls) == 1
        assert len(instances) == thread_count
        assert all(instance is instances[0] for instance in instances)
