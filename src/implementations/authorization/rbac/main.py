from enum import StrEnum


class ActionType(StrEnum):
    CREATE = "create"
    READ = "read"
    WRITE = "write"
    PUBLISH = "publish"


class RoleType(StrEnum):
    ADMIN = "admin"
    EDITOR = "editor"
    VIEWER = "viewer"


class User:
    """ユーザークラス"""

    def __init__(self, name: str, role: RoleType) -> None:
        self.name = name
        self.role = role


class Folder:
    """フォルダクラス"""

    resource_name = "folder"

    def __init__(self, name: str) -> None:
        self.name = name


class Document:
    """ドキュメントクラス"""

    resource_name = "document"

    def __init__(self, title: str) -> None:
        self.title = title


PERMISSIONS: dict[str, dict[RoleType, list[ActionType]]] = {
    "folder": {
        RoleType.ADMIN: [ActionType.CREATE],
        RoleType.EDITOR: [],
        RoleType.VIEWER: [],
    },
    "document": {
        RoleType.ADMIN: [ActionType.READ, ActionType.WRITE, ActionType.PUBLISH],
        RoleType.EDITOR: [ActionType.READ, ActionType.WRITE],
        RoleType.VIEWER: [ActionType.READ],
    },
}


def allow(actor: User, action: ActionType, resource):
    return action in PERMISSIONS[resource.resource_name][actor.role]


def main() -> None:
    # ユーザーを作成
    admin = User("Alice", RoleType.ADMIN)
    editor = User("Bob", RoleType.EDITOR)
    viewer = User("Charlie", RoleType.VIEWER)

    # リソースを作成
    folder = Folder("フォルダー")
    doc = Document("ドキュメント")

    # 認可チェック
    print()
    # folder
    print(f"Admin :作成:フォルダ {allow(admin, ActionType.CREATE, folder)}")
    print(f"Editor:作成:フォルダ: {allow(editor, ActionType.CREATE, folder)}")
    print(f"Viewer:作成:フォルダ: {allow(viewer, ActionType.CREATE, folder)}")
    print()
    # document
    print(f"Admin :閲覧:ドキュメント: {allow(admin, ActionType.READ, doc)}")
    print(f"Admin :編集:ドキュメント: {allow(admin, ActionType.WRITE, doc)}")
    print(f"Admin :公開:ドキュメント: {allow(admin, ActionType.PUBLISH, doc)}")
    print(f"Editor:閲覧:ドキュメント: {allow(editor, ActionType.READ, doc)}")
    print(f"Editor:編集:ドキュメント: {allow(editor, ActionType.WRITE, doc)}")
    print(f"Editor:公開:ドキュメント: {allow(editor, ActionType.PUBLISH, doc)}")
    print(f"Viewer:閲覧:ドキュメント: {allow(viewer, ActionType.READ, doc)}")
    print(f"Viewer:編集:ドキュメント: {allow(viewer, ActionType.WRITE, doc)}")
    print(f"Viewer:公開:ドキュメント: {allow(viewer, ActionType.PUBLISH, doc)}")
    print()


if __name__ == "__main__":
    main()
