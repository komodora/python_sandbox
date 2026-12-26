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
