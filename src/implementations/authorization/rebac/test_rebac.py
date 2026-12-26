import pytest
from rebac import ActionType, Document, Group, User, allow

ENGINEERING = Group("エンジニアリング")
MARKETING = Group("マーケティング")
SALES = Group("セールス")


@pytest.fixture
def alice() -> User:
    return User("Alice", [ENGINEERING])


@pytest.fixture
def bob() -> User:
    return User("Bob", [ENGINEERING, MARKETING])


@pytest.fixture
def charlie() -> User:
    return User("Charlie", [MARKETING, SALES])


class Test所有者:
    def test_自分のドキュメントは読める(self, alice: User) -> None:
        assert allow(alice, ActionType.READ, Document("計画", owner=alice))

    def test_自分のドキュメントは書ける(self, alice: User) -> None:
        assert allow(alice, ActionType.WRITE, Document("計画", owner=alice))

    def test_どのグループにも属していなくても自分のドキュメントは読み書きできる(
        self,
    ) -> None:
        loner = User("Dave")
        doc = Document("メモ", owner=loner)

        assert allow(loner, ActionType.READ, doc)
        assert allow(loner, ActionType.WRITE, doc)


class Test同じグループのメンバー:
    def test_所有者と同じグループに属していれば読める(
        self, alice: User, bob: User
    ) -> None:
        assert allow(bob, ActionType.READ, Document("計画", owner=alice))

    def test_所有者と同じグループに属していても書けない(
        self, alice: User, bob: User
    ) -> None:
        assert not allow(bob, ActionType.WRITE, Document("計画", owner=alice))

    def test_複数のグループのうち1つでも共通していれば読める(
        self, bob: User, charlie: User
    ) -> None:
        assert allow(charlie, ActionType.READ, Document("議事録", owner=bob))

    def test_共通のグループが無ければ読めない(self, alice: User, charlie: User) -> None:
        assert not allow(charlie, ActionType.READ, Document("計画", owner=alice))

    def test_関係は推移しない(self, alice: User, charlie: User) -> None:
        # Alice と Bob, Bob と Charlie は同じグループだが, Alice と Charlie は違う
        assert not allow(alice, ActionType.READ, Document("営業資料", owner=charlie))


def test_関係が変われば同じユーザーでも権限が変わる(alice: User) -> None:
    doc = Document("計画", owner=alice)
    newcomer = User("Eve")
    assert not allow(newcomer, ActionType.READ, doc)

    newcomer.groups.append(ENGINEERING)

    assert allow(newcomer, ActionType.READ, doc)
