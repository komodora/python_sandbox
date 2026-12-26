import pytest
import registry
from registry import Data, get_handler, register_handler


@pytest.fixture(autouse=True)
def empty_registry(monkeypatch: pytest.MonkeyPatch) -> None:
    # 登録先はモジュール全体で共有されるため, テストごとに空の辞書に差し替える
    monkeypatch.setattr(registry, "_registry", {})


def test_デコレータで登録した関数を形式名で取り出せる() -> None:
    exported: list[Data] = []

    @register_handler("json")
    def export_json(data: Data) -> None:
        exported.append(data)

    get_handler("json")({"name": "Alice"})

    assert exported == [{"name": "Alice"}]


def test_形式ごとに別の関数が登録される() -> None:
    calls: list[str] = []

    @register_handler("json")
    def export_json(_data: Data) -> None:
        calls.append("json")

    @register_handler("csv")
    def export_csv(_data: Data) -> None:
        calls.append("csv")

    get_handler("csv")({})
    get_handler("json")({})

    assert calls == ["csv", "json"]


def test_登録されていない形式はValueErrorになる() -> None:
    with pytest.raises(ValueError, match="Unsupported format: xml"):
        get_handler("xml")


def test_同じ形式で登録し直すと後から登録した関数に置き換わる() -> None:
    calls: list[str] = []

    @register_handler("json")
    def old_export(_data: Data) -> None:
        calls.append("old")

    @register_handler("json")
    def new_export(_data: Data) -> None:
        calls.append("new")

    get_handler("json")({})

    assert calls == ["new"]


def test_デコレータを付けた関数はそのまま呼び出せる() -> None:
    @register_handler("json")
    def export_json(data: Data) -> None:
        data["exported"] = True

    data: Data = {}
    export_json(data)

    assert data == {"exported": True}


def test_デコレータを付けても関数名は元のまま() -> None:
    @register_handler("json")
    def export_json(_data: Data) -> None:
        pass

    assert export_json.__name__ == "export_json"
    assert get_handler("json").__name__ == "export_json"
