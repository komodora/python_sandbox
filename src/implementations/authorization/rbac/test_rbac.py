import pytest
from rbac import ActionType, Document, Folder, RoleType, User, allow

ADMIN = RoleType.ADMIN
EDITOR = RoleType.EDITOR
VIEWER = RoleType.VIEWER


@pytest.mark.parametrize(
    ("role", "expected"),
    [(ADMIN, True), (EDITOR, False), (VIEWER, False)],
)
def test_フォルダを作成できるのはadminだけ(role: RoleType, *, expected: bool) -> None:
    assert allow(User("user", role), ActionType.CREATE, Folder("folder")) is expected


@pytest.mark.parametrize(
    ("role", "action", "expected"),
    [
        (ADMIN, ActionType.READ, True),
        (ADMIN, ActionType.WRITE, True),
        (ADMIN, ActionType.PUBLISH, True),
        (EDITOR, ActionType.READ, True),
        (EDITOR, ActionType.WRITE, True),
        (EDITOR, ActionType.PUBLISH, False),
        (VIEWER, ActionType.READ, True),
        (VIEWER, ActionType.WRITE, False),
        (VIEWER, ActionType.PUBLISH, False),
    ],
)
def test_ドキュメントへの操作はロールごとに許可が決まる(
    role: RoleType, action: ActionType, *, expected: bool
) -> None:
    assert allow(User("user", role), action, Document("doc")) is expected


def test_同じロールなら誰でも同じ権限になる() -> None:
    alice = User("Alice", EDITOR)
    bob = User("Bob", EDITOR)
    doc = Document("doc")

    for action in [ActionType.READ, ActionType.WRITE, ActionType.PUBLISH]:
        assert allow(alice, action, doc) == allow(bob, action, doc)


def test_リソースの種類が違えば同じロールでも権限が変わる() -> None:
    admin = User("Alice", ADMIN)

    assert allow(admin, ActionType.CREATE, Folder("folder"))
    assert not allow(admin, ActionType.CREATE, Document("doc"))
