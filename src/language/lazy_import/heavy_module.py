import time

# 読み込みに時間がかかるモジュールを再現する
print("heavy_module: 読み込み開始")
time.sleep(1)
print("heavy_module: 読み込み完了")

VALUE = 42


def greet(name: str) -> str:
    return f"こんにちは, {name}"
