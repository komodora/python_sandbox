from pathlib import Path

from oso import Oso


class User:
    """ユーザークラス"""

    def __init__(self, name: str, department: str, clearance_level: int) -> None:
        self.name = name
        self.department = department
        self.clearance_level = clearance_level


class Document:
    """ドキュメントクラス"""

    def __init__(
        self, title: str, department: str, classification: str, min_clearance: int
    ) -> None:
        self.title = title
        self.department = department
        self.classification = classification
        self.min_clearance = min_clearance


def main() -> None:
    """メイン関数"""
    # Osoインスタンスを作成
    oso = Oso()

    # クラスを登録
    oso.register_class(User)
    oso.register_class(Document)

    # Polarポリシーファイルを読み込み
    policy_path = Path(__file__).parent / "policy.polar"
    oso.load_files([str(policy_path)])

    # ユーザーを作成(属性: 部署、機密レベル)
    user1 = User("Alice", "Engineering", 5)
    user2 = User("Bob", "Marketing", 3)
    user3 = User("Charlie", "Engineering", 4)

    # ドキュメントを作成(属性: 部署、分類、最小機密レベル)
    eng_doc = Document("技術仕様書", "Engineering", "confidential", 4)
    mkt_doc = Document("マーケティング資料", "Marketing", "public", 1)
    secret_doc = Document("極秘文書", "Engineering", "secret", 5)

    # 認可チェック
    print("=== ABAC 認可チェック ===")
    print(
        f"Alice (Engineering, L5) が技術仕様書を読めるか: "
        f"{oso.is_allowed(user1, 'read', eng_doc)}"
    )
    print(
        f"Bob (Marketing, L3) が技術仕様書を読めるか: "
        f"{oso.is_allowed(user2, 'read', eng_doc)}"
    )
    print(
        f"Charlie (Engineering, L4) が技術仕様書を読めるか: "
        f"{oso.is_allowed(user3, 'read', eng_doc)}"
    )
    print(f"Alice が極秘文書を読めるか: {oso.is_allowed(user1, 'read', secret_doc)}")
    print(f"Charlie が極秘文書を読めるか: {oso.is_allowed(user3, 'read', secret_doc)}")
    print(
        f"Bob がマーケティング資料を読めるか: {oso.is_allowed(user2, 'read', mkt_doc)}"
    )


if __name__ == "__main__":
    main()
