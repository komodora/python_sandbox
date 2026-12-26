"""abc の標準的な使い方: 共通の手順を抽象クラスに, 形式ごとの違いをサブクラスに書く."""

import csv
import io
import json
import sys
from abc import ABC, abstractmethod
from pathlib import Path
lazy from collections.abc import Sequence

type Row = dict[str, str | int]


class Exporter(ABC):
    """行のデータをファイルに書き出す. 形式ごとの違いだけをサブクラスで実装する"""

    @property
    @abstractmethod
    def extension(self) -> str:
        """書き出すファイルの拡張子 (例: ".csv")"""

    @abstractmethod
    def serialize(self, rows: Sequence[Row]) -> str:
        """行のデータをファイルの中身に変換する"""

    def export(self, rows: Sequence[Row], directory: Path, name: str) -> Path:
        # 書き出しの手順は抽象クラスに置き, サブクラスは変換だけを実装する
        path = (directory / name).with_suffix(self.extension)
        path.write_text(self.serialize(rows), encoding="utf-8")
        return path


class CsvExporter(Exporter):
    @property
    def extension(self) -> str:
        return ".csv"

    def serialize(self, rows: Sequence[Row]) -> str:
        if not rows:
            return ""
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return buffer.getvalue()


class JsonExporter(Exporter):
    @property
    def extension(self) -> str:
        return ".json"

    def serialize(self, rows: Sequence[Row]) -> str:
        return json.dumps(list(rows), ensure_ascii=False, indent=2) + "\n"


def export_all(
    exporters: Sequence[Exporter], rows: Sequence[Row], directory: Path, name: str
) -> list[Path]:
    """呼び出す側は Exporter という抽象だけに依存し, 具体的な形式を知らない"""
    return [exporter.export(rows, directory, name) for exporter in exporters]


def main() -> int:
    rows: list[Row] = [
        {"name": "apple", "price": 120},
        {"name": "banana", "price": 80},
    ]
    directory = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    for path in export_all([CsvExporter(), JsonExporter()], rows, directory, "fruits"):
        print(f"書き出した: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
