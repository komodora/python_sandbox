from pathlib import Path

from oso import Oso


class User:
    """ユーザークラス"""

    def __init__(self, name: str, groups: list["Group"] | None = None) -> None:
        self.name = name
        self.groups = groups or []


class Document:
    """ドキュメントクラス"""

    def __init__(self, title: str, owner: User) -> None:
        self.title = title
        self.owner = owner


class Group:
    """グループクラス"""

    def __init__(self, name: str) -> None:
        self.name = name


def main() -> None:
    """メイン関数"""
    # Osoインスタンスを作成
    oso = Oso()

    # クラスを登録
    oso.register_class(User)
    oso.register_class(Document)
    oso.register_class(Group)

    # Polarポリシーファイルを読み込み
    policy_path = Path(__file__).parent / "policy.polar"
    oso.load_files([str(policy_path)])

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
    print(f"Alice  :閲覧:自分のドキュメント: {oso.is_allowed(alice, 'read', doc1)}")
    print(f"Alice  :編集:自分のドキュメント: {oso.is_allowed(alice, 'write', doc1)}")
    print(f"Bob    :閲覧:自分のドキュメント: {oso.is_allowed(bob, 'read', doc2)}")
    print(f"Charlie:閲覧:自分のドキュメント: {oso.is_allowed(charlie, 'read', doc3)}")
    print()
    print("=== 同じグループのメンバーの権限 ===")
    bob_read_doc1 = oso.is_allowed(bob, "read", doc1)
    msg = "Bob    :閲覧:Aliceのドキュメント(同じエンジニアリンググループ)"
    print(f"{msg}: {bob_read_doc1}")
    alice_read_doc2 = oso.is_allowed(alice, "read", doc2)
    msg = "Alice  :閲覧:Bobのドキュメント(同じエンジニアリンググループ)"
    print(f"{msg}: {alice_read_doc2}")
    charlie_read_doc2 = oso.is_allowed(charlie, "read", doc2)
    msg = "Charlie:閲覧:Bobのドキュメント(同じマーケティンググループ)"
    print(f"{msg}: {charlie_read_doc2}")
    charlie_read_doc1 = oso.is_allowed(charlie, "read", doc1)
    msg = "Charlie:閲覧:Aliceのドキュメント(グループが異なる)"
    print(f"{msg}: {charlie_read_doc1}")
    print()


if __name__ == "__main__":
    main()
