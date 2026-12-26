import json
lazy from pathlib import Path

import pytest
from exporters import CsvExporter, Exporter, JsonExporter, Row, export_all

ROWS: list[Row] = [{"name": "apple", "price": 120}, {"name": "banana", "price": 80}]


class Test抽象クラスとしての制約:
    def test_抽象クラスはインスタンス化できない(self) -> None:
        with pytest.raises(TypeError, match="Can't instantiate abstract class"):
            Exporter()  # type: ignore[abstract]

    def test_抽象メソッドを実装し忘れたサブクラスはインスタンス化できない(
        self,
    ) -> None:
        class NoSerialize(Exporter):
            @property
            def extension(self) -> str:
                return ".txt"

        with pytest.raises(TypeError, match="abstract method 'serialize'"):
            NoSerialize()  # type: ignore[abstract]

    def test_抽象プロパティも実装しないとインスタンス化できない(self) -> None:
        class NoExtension(Exporter):
            def serialize(self, _rows: object) -> str:
                return ""

        with pytest.raises(TypeError, match="abstract method 'extension'"):
            NoExtension()  # type: ignore[abstract]


class Test形式ごとの実装:
    def test_CSVはヘッダ付きで書き出す(self) -> None:
        assert CsvExporter().serialize(ROWS) == "name,price\napple,120\nbanana,80\n"

    def test_行が無ければCSVは空になる(self) -> None:
        assert CsvExporter().serialize([]) == ""

    def test_JSONは行のリストとして書き出す(self) -> None:
        assert json.loads(JsonExporter().serialize(ROWS)) == ROWS


class Test共通の手順:
    def test_抽象クラスの具象メソッドで拡張子付きのファイルに書き出す(
        self, tmp_path: Path
    ) -> None:
        path = CsvExporter().export(ROWS, tmp_path, "fruits")

        assert path == tmp_path / "fruits.csv"
        assert path.read_text(encoding="utf-8").startswith("name,price\n")

    def test_新しい形式は抽象メソッドを実装するだけで共通の手順に乗る(
        self, tmp_path: Path
    ) -> None:
        class TsvExporter(Exporter):
            @property
            def extension(self) -> str:
                return ".tsv"

            def serialize(self, _rows: object) -> str:
                return "name\tprice\n"

        path = TsvExporter().export(ROWS, tmp_path, "fruits")

        assert path.name == "fruits.tsv"
        assert path.read_text(encoding="utf-8") == "name\tprice\n"


class Test抽象に依存する呼び出し側:
    def test_どの形式かを知らずにまとめて書き出せる(self, tmp_path: Path) -> None:
        paths = export_all([CsvExporter(), JsonExporter()], ROWS, tmp_path, "fruits")

        assert [path.name for path in paths] == ["fruits.csv", "fruits.json"]

    def test_具体的なクラスはどれもExporterとして扱える(self) -> None:
        assert all(
            isinstance(exporter, Exporter)
            for exporter in [CsvExporter(), JsonExporter()]
        )
