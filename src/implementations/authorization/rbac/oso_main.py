from pathlib import Path

from oso import Oso


class User:
    """ユーザークラス"""

    def __init__(self, name: str, role: str) -> None:
        self.name = name
        self.role = role


class Folder:
    """フォルダクラス"""

    def __init__(self, name: str) -> None:
        self.name = name


class Document:
    """ドキュメントクラス"""

    def __init__(self, title: str) -> None:
        self.title = title


def main() -> None:
    """メイン関数"""
    # Osoインスタンスを作成
    oso = Oso()

    # クラスを登録
    oso.register_class(User)
    oso.register_class(Folder)
    oso.register_class(Document)

    # Polarポリシーファイルを読み込み
    policy_path = Path(__file__).parent / "policy.polar"
    oso.load_files([str(policy_path)])

    # ユーザーを作成
    admin = User("Alice", "admin")
    editor = User("Bob", "editor")
    viewer = User("Charlie", "viewer")

    # リソースを作成
    folder = Folder("フォルダー")
    doc = Document("ドキュメント")

    # 認可チェック
    print()
    # folder
    print(f"Admin :作成:フォルダ {oso.is_allowed(admin, 'create', folder)}")
    print(f"Editor:作成:フォルダ: {oso.is_allowed(editor, 'create', folder)}")
    print(f"Viewer:作成:フォルダ: {oso.is_allowed(viewer, 'create', folder)}")
    print()
    # document
    print(f"Admin:閲覧:ドキュメント: {oso.is_allowed(admin, 'read', doc)}")
    print(f"Admin:編集:ドキュメント: {oso.is_allowed(admin, 'write', doc)}")
    print(f"Admin:公開:ドキュメント: {oso.is_allowed(admin, 'publish', doc)}")
    print(f"Editor:閲覧:ドキュメント: {oso.is_allowed(editor, 'read', doc)}")
    print(f"Editor:編集:ドキュメント: {oso.is_allowed(editor, 'write', doc)}")
    print(f"Editor:公開:ドキュメント: {oso.is_allowed(editor, 'publish', doc)}")
    print(f"Viewer:閲覧:ドキュメント: {oso.is_allowed(viewer, 'read', doc)}")
    print(f"Viewer:編集:ドキュメント: {oso.is_allowed(viewer, 'write', doc)}")
    print(f"Viewer:公開:ドキュメント: {oso.is_allowed(viewer, 'publish', doc)}")
    print()


if __name__ == "__main__":
    main()
