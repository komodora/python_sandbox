# 属性ベースのアクセス制御ルール
# 同じ部署に所属し、機密レベルが十分高い場合にアクセス可能
allow(actor: User, "read", resource: Document) if
    actor.department = resource.department and
    actor.clearance_level >= resource.min_clearance;

# 公開文書は誰でも読める
allow(_actor: User, "read", resource: Document) if
    resource.classification = "public";

