from collections.abc import Callable
from enum import StrEnum


class ActionType(StrEnum):
    READ = "read"
    WRITE = "write"


class Group:
    """グループクラス"""

    def __init__(self, name: str) -> None:
        self.name = name


class User:
    """ユーザークラス"""

    def __init__(self, name: str, groups: list[Group] | None = None) -> None:
        self.name = name
        self.groups = groups or []


class Document:
    """ドキュメントクラス"""

    def __init__(self, title: str, owner: User) -> None:
        self.title = title
        self.owner = owner


# 関係の定義
def is_owner(user: User, doc: Document) -> bool:
    """ユーザーがドキュメントの所有者である関係"""
    return doc.owner is user


def is_member_of(user: User, group: Group) -> bool:
    """ユーザーがグループのメンバーである関係"""
    return group in user.groups


def in_same_group(user1: User, user2: User) -> bool:
    """2人のユーザーが同じグループに属している関係"""
    return any(is_member_of(user2, group) for group in user1.groups)


def is_owner_group_member(user: User, doc: Document) -> bool:
    """ユーザーがドキュメントの所有者と同じグループに属している関係"""
    return in_same_group(user, doc.owner)


# 権限の定義: 操作ごとに, 許可の条件となる関係を並べる
type RelationFn = Callable[[User, Document], bool]

PERMISSIONS: dict[ActionType, list[RelationFn]] = {
    # 所有者と, 所有者と同じグループのメンバーは読み取り可能
    ActionType.READ: [is_owner, is_owner_group_member],
    # 所有者のみ書き込み可能
    ActionType.WRITE: [is_owner],
}


def allow(actor: User, action: ActionType, resource: Document) -> bool:
    """関係ベースのアクセス制御を評価"""
    return any(relation(actor, resource) for relation in PERMISSIONS[action])


def main() -> None:
    # グループを作成
    engineering = Group("エンジニアリング")
    marketing = Group("マーケティング")
    sales = Group("セールス")

    # ユーザーを作成(複数のグループに所属可能)
    alice = User("Alice", [engineering])
    bob = User("Bob", [engineering, marketing])
    charlie = User("Charlie", [marketing, sales])

    # ドキュメントを作成(所有者を設定)
    doc1 = Document("プロジェクト計画", alice)
    doc2 = Document("会議議事録", bob)
    doc3 = Document("営業資料", charlie)

    # 認可チェック
    print()
    print("=== 所有者の権限 ===")
    print(f"Alice  :閲覧:自分のドキュメント: {allow(alice, ActionType.READ, doc1)}")
    print(f"Alice  :編集:自分のドキュメント: {allow(alice, ActionType.WRITE, doc1)}")
    print(f"Bob    :閲覧:自分のドキュメント: {allow(bob, ActionType.READ, doc2)}")
    print(f"Charlie:閲覧:自分のドキュメント: {allow(charlie, ActionType.READ, doc3)}")
    print()
    print("=== 同じグループのメンバーの権限 ===")
    bob_read_doc1 = allow(bob, ActionType.READ, doc1)
    msg = "Bob    :閲覧:Aliceのドキュメント(同じエンジニアリンググループ)"
    print(f"{msg}: {bob_read_doc1}")
    alice_read_doc2 = allow(alice, ActionType.READ, doc2)
    msg = "Alice  :閲覧:Bobのドキュメント(同じエンジニアリンググループ)"
    print(f"{msg}: {alice_read_doc2}")
    charlie_read_doc2 = allow(charlie, ActionType.READ, doc2)
    msg = "Charlie:閲覧:Bobのドキュメント(同じマーケティンググループ)"
    print(f"{msg}: {charlie_read_doc2}")
    charlie_read_doc1 = allow(charlie, ActionType.READ, doc1)
    msg = "Charlie:閲覧:Aliceのドキュメント(グループが異なる)"
    print(f"{msg}: {charlie_read_doc1}")
    print()


if __name__ == "__main__":
    main()
