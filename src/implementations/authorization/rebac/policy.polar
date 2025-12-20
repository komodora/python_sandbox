# 関係の定義
# ユーザーがドキュメントの所有者である関係
owner(user: User, doc: Document) if doc.owner = user;

# ユーザーがグループのメンバーである関係
member_of_group(user: User, group: Group) if
    group in user.groups;

# 2人のユーザーが同じグループに属している関係
same_group(user1: User, user2: User) if
    member_of_group(user1, group) and
    member_of_group(user2, group);

# 権限の定義
# 所有者は読み書き可能
allow(actor: User, "read", resource: Document) if
    owner(actor, resource);

allow(actor: User, "write", resource: Document) if
    owner(actor, resource);

# 同じグループのメンバーは読み取り可能
allow(actor: User, "read", resource: Document) if
    owner(owner_user, resource) and
    same_group(actor, owner_user);

