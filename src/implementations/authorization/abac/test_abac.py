import pytest
from abac import ActionType, Document, User, allow

PUBLIC_DOC = Document(title="公開ドキュメント", classification="public")
ENGINEERING_DOC = Document(
    title="エンジニアリング機密文書",
    department="engineering",
    min_clearance=4,
    classification="confidential",
)


class Test公開文書:
    @pytest.mark.parametrize(
        "user",
        [User("Alice", "engineering", 5), User("Charlie", "marketing", 0)],
    )
    def test_部署や機密レベルに関係なく誰でも読める(self, user: User) -> None:
        assert allow(user, ActionType.READ, PUBLIC_DOC)

    def test_読み取り以外の操作は許可されない(self) -> None:
        user = User("Alice", "engineering", 5)

        assert not allow(user, ActionType.WRITE, PUBLIC_DOC)


class Test機密文書:
    def test_同じ部署で機密レベルが足りていれば読める(self) -> None:
        user = User("Alice", "engineering", 5)

        assert allow(user, ActionType.READ, ENGINEERING_DOC)

    def test_機密レベルがちょうど必要な値でも読める(self) -> None:
        user = User("Alice", "engineering", 4)

        assert allow(user, ActionType.READ, ENGINEERING_DOC)

    def test_同じ部署でも機密レベルが足りなければ読めない(self) -> None:
        user = User("Bob", "engineering", 3)

        assert not allow(user, ActionType.READ, ENGINEERING_DOC)

    def test_機密レベルが足りていても部署が違えば読めない(self) -> None:
        user = User("Charlie", "marketing", 5)

        assert not allow(user, ActionType.READ, ENGINEERING_DOC)

    def test_条件を満たしていても読み取り以外の操作は許可されない(self) -> None:
        user = User("Alice", "engineering", 5)

        assert not allow(user, ActionType.WRITE, ENGINEERING_DOC)

    def test_部署が決まっていない機密文書は誰も読めない(self) -> None:
        doc = Document(title="部署なし", min_clearance=0, classification="secret")

        assert not allow(User("Alice", "engineering", 5), ActionType.READ, doc)
