import sys
import time

# lazy はモジュールの最上位でのみ書ける. 関数やクラス, try の中では SyntaxError になる
lazy import heavy_module
lazy import not_exist_module
lazy from heavy_module import greet

START = time.perf_counter()


def elapsed() -> str:
    return f"{time.perf_counter() - START:.2f}s"


def is_loaded() -> bool:
    return "heavy_module" in sys.modules


def show_deferred_loading() -> None:
    """名前を最初に使うまでモジュールが読み込まれないことを確認する"""
    print("=== 読み込みの遅延 ===")
    print(f"[{elapsed()}] 使う前: 読み込み済み = {is_loaded()}")
    print(f"[{elapsed()}] 使う前の型: {type(globals()['greet']).__name__}")

    value = heavy_module.VALUE
    print(f"[{elapsed()}] heavy_module.VALUE = {value}")
    print(f"[{elapsed()}] 使った後: 読み込み済み = {is_loaded()}")

    # 一度読み込まれれば, 同じモジュールの他の名前は待たずに使える
    print(f"[{elapsed()}] {greet('Alice')}")
    print(f"[{elapsed()}] 使った後の型: {type(globals()['greet']).__name__}")
    print()


def show_deferred_error() -> None:
    """存在しないモジュールのエラーも, 最初に使うときまで遅れることを確認する"""
    print("=== エラーの遅延 ===")
    print("lazy import not_exist_module の行はエラーにならずに通過している")
    try:
        _ = not_exist_module.anything
    except ImportError as e:
        print(f"使った時点で {type(e).__name__}: {e}")
    print()


def main() -> None:
    print()
    show_deferred_loading()
    show_deferred_error()


if __name__ == "__main__":
    main()
