# ユーザーのロールを取得するヘルパー関数
has_role(user: User, role: String) if user.role = role;

# フォルダの作成権限: admin が可能
allow(actor: User, "create", _resource: Folder) if
    has_role(actor, "admin");

# ドキュメントの読み取り権限: viewer, editor, admin が可能
allow(actor: User, "read", _resource: Document) if
    has_role(actor, "viewer") or
    has_role(actor, "editor") or
    has_role(actor, "admin");

# ドキュメントの書き込み権限: editor, admin が可能
allow(actor: User, "write", _resource: Document) if
    has_role(actor, "editor") or
    has_role(actor, "admin");

# ドキュメントの公開権限: admin が可能
allow(actor: User, "publish", _resource: Document) if
    has_role(actor, "admin");