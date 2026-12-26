from pathlib import Path, PurePosixPath

import pytest


class Testパスの組み立て:
    def test_スラッシュ演算子でパスをつなげる(self) -> None:
        assert PurePosixPath("/usr") / "local" / "bin" == PurePosixPath(
            "/usr/local/bin"
        )

    def test_絶対パスをつなぐと前のパスは捨てられる(self) -> None:
        assert PurePosixPath("/usr") / "/etc" == PurePosixPath("/etc")

    def test_文字列に戻すにはstrを使う(self) -> None:
        assert str(PurePosixPath("/usr") / "bin") == "/usr/bin"


class Testパスの要素:
    path = PurePosixPath("/home/alice/report.tar.gz")

    def test_nameはファイル名(self) -> None:
        assert self.path.name == "report.tar.gz"

    def test_suffixは最後の拡張子だけ(self) -> None:
        assert self.path.suffix == ".gz"

    def test_suffixesはすべての拡張子(self) -> None:
        assert self.path.suffixes == [".tar", ".gz"]

    def test_stemは最後の拡張子を除いた名前(self) -> None:
        assert self.path.stem == "report.tar"

    def test_parentは親ディレクトリ(self) -> None:
        assert self.path.parent == PurePosixPath("/home/alice")

    def test_partsはパスを要素に分けたもの(self) -> None:
        assert self.path.parts == ("/", "home", "alice", "report.tar.gz")


class Testパスの変換:
    def test_with_suffixで拡張子を差し替えた新しいパスを作る(self) -> None:
        path = PurePosixPath("data/report.csv")

        assert path.with_suffix(".json") == PurePosixPath("data/report.json")
        assert path == PurePosixPath("data/report.csv")

    def test_with_nameでファイル名を差し替える(self) -> None:
        assert PurePosixPath("data/a.csv").with_name("b.csv") == PurePosixPath(
            "data/b.csv"
        )

    def test_relative_toで基準からの相対パスにする(self) -> None:
        path = PurePosixPath("/home/alice/docs/memo.txt")

        assert path.relative_to("/home/alice") == PurePosixPath("docs/memo.txt")

    def test_基準の外にあるパスはrelative_toでValueErrorになる(self) -> None:
        with pytest.raises(ValueError, match="is not in the subpath"):
            PurePosixPath("/etc/hosts").relative_to("/home/alice")

    def test_is_relative_toで基準の下にあるか確かめられる(self) -> None:
        path = PurePosixPath("/home/alice/memo.txt")

        assert path.is_relative_to("/home/alice")
        assert not path.is_relative_to("/etc")


class Testファイル操作:
    def test_write_textで書いた内容をread_textで読める(self, tmp_path: Path) -> None:
        file = tmp_path / "memo.txt"

        file.write_text("こんにちは", encoding="utf-8")

        assert file.read_text(encoding="utf-8") == "こんにちは"

    def test_存在しない親ディレクトリにはファイルを書けない(
        self, tmp_path: Path
    ) -> None:
        with pytest.raises(FileNotFoundError):
            (tmp_path / "a" / "b.txt").write_text("x")

    def test_mkdirのparentsで途中のディレクトリもまとめて作る(
        self, tmp_path: Path
    ) -> None:
        directory = tmp_path / "a" / "b" / "c"

        directory.mkdir(parents=True)

        assert directory.is_dir()

    def test_既にあるディレクトリをmkdirするとFileExistsErrorになる(
        self, tmp_path: Path
    ) -> None:
        with pytest.raises(FileExistsError):
            tmp_path.mkdir()

    def test_exist_okを付けると既にあってもエラーにならない(
        self, tmp_path: Path
    ) -> None:
        tmp_path.mkdir(exist_ok=True)

        assert tmp_path.exists()

    def test_Pathを作るだけではファイルは作られない(self, tmp_path: Path) -> None:
        file = tmp_path / "not_created.txt"

        assert not file.exists()


class Testファイルの検索:
    @pytest.fixture
    def tree(self, tmp_path: Path) -> Path:
        for relative in ["a.py", "b.txt", "pkg/c.py", "pkg/sub/d.py"]:
            file = tmp_path / relative
            file.parent.mkdir(parents=True, exist_ok=True)
            file.touch()
        return tmp_path

    def test_globは直下だけを探す(self, tree: Path) -> None:
        names = sorted(path.name for path in tree.glob("*.py"))

        assert names == ["a.py"]

    def test_rglobはサブディレクトリまで探す(self, tree: Path) -> None:
        names = sorted(path.name for path in tree.rglob("*.py"))

        assert names == ["a.py", "c.py", "d.py"]

    def test_globでもアスタリスク2つでサブディレクトリまで探せる(
        self, tree: Path
    ) -> None:
        assert sorted(tree.glob("**/*.py")) == sorted(tree.rglob("*.py"))

    def test_iterdirは直下のファイルとディレクトリを返す(self, tree: Path) -> None:
        names = sorted(path.name for path in tree.iterdir())

        assert names == ["a.py", "b.txt", "pkg"]
