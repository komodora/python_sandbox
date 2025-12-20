from collections.abc import Callable
from enum import StrEnum
from functools import wraps


class ActionType(StrEnum):
    CREATE = "create"
    READ = "read"
    WRITE = "write"
    PUBLISH = "publish"


class User:
    """ユーザークラス(属性ベース)"""

    def __init__(self, name: str, department: str, clearance_level: int) -> None:
        self.name = name
        self.department = department
        self.clearance_level = clearance_level


class Document:
    """ドキュメントクラス(属性ベース)"""

    resource_name = "document"

    def __init__(
        self,
        title: str,
        department: str | None = None,
        min_clearance: int = 0,
        classification: str = "public",
    ) -> None:
        self.title = title
        self.department = department
        self.min_clearance = min_clearance
        self.classification = classification


# Registryパターン: ポリシールールの登録
type RuleFn = Callable[[User, ActionType, Document], bool]

_registry: list[RuleFn] = []


def register_rule(fn: RuleFn) -> RuleFn:
    """ポリシールールを登録するデコレータ"""

    @wraps(fn)
    def wrapper(actor: User, action: ActionType, resource: Document) -> bool:
        return fn(actor, action, resource)

    _registry.append(wrapper)
    return wrapper


def get_all_rules() -> list[RuleFn]:
    """登録されているすべてのルールを取得"""
    return _registry.copy()


# ABACポリシールール定義
# ルールは関数として定義し、@register_ruleデコレータで自動登録される


# ルール1: 同じ部署に所属し、機密レベルが十分高い場合にアクセス可能
@register_rule
def rule_same_department_sufficient_clearance(
    actor: User, action: ActionType, resource: Document
) -> bool:
    """同じ部署に所属し、機密レベルが十分高い場合にアクセス可能"""
    if action != ActionType.READ:
        return False
    if resource.department is None:
        return False
    return (
        actor.department == resource.department
        and actor.clearance_level >= resource.min_clearance
    )


# ルール2: 公開文書は誰でも読める
@register_rule
def rule_public_document(_actor: User, action: ActionType, resource: Document) -> bool:
    """公開文書は誰でも読める"""
    if action != ActionType.READ:
        return False
    return resource.classification == "public"


def allow(actor: User, action: ActionType, resource: Document) -> bool:
    """属性ベースのアクセス制御を評価"""
    # 登録されているすべてのルールを順番に評価し、どれかがTrueを返せば許可
    for rule in get_all_rules():  # noqa: SIM110
        if rule(actor, action, resource):
            return True
    return False


def main() -> None:
    # ユーザーを作成(属性付き)
    alice = User("Alice", department="engineering", clearance_level=5)
    bob = User("Bob", department="engineering", clearance_level=3)
    charlie = User("Charlie", department="marketing", clearance_level=2)

    # リソースを作成(属性付き)
    public_doc = Document(title="公開ドキュメント", classification="public")
    engineering_doc = Document(
        title="エンジニアリング機密文書",
        department="engineering",
        min_clearance=4,
        classification="confidential",
    )
    marketing_doc = Document(
        title="マーケティング機密文書",
        department="marketing",
        min_clearance=2,
        classification="confidential",
    )

    # 認可チェック
    print()
    print("=== 公開ドキュメント ===")
    print(f"Alice  :閲覧: {allow(alice, ActionType.READ, public_doc)}")
    print(f"Bob    :閲覧: {allow(bob, ActionType.READ, public_doc)}")
    print(f"Charlie:閲覧: {allow(charlie, ActionType.READ, public_doc)}")
    print()

    print("=== エンジニアリング機密文書(機密レベル4以上) ===")
    print(f"Alice  :閲覧: {allow(alice, ActionType.READ, engineering_doc)}")
    print(f"Bob    :閲覧: {allow(bob, ActionType.READ, engineering_doc)}")
    print(f"Charlie:閲覧: {allow(charlie, ActionType.READ, engineering_doc)}")
    print()

    print("=== マーケティング機密文書(機密レベル2以上)===")
    print(f"Alice  :閲覧: {allow(alice, ActionType.READ, marketing_doc)}")
    print(f"Bob    :閲覧: {allow(bob, ActionType.READ, marketing_doc)}")
    print(f"Charlie:閲覧: {allow(charlie, ActionType.READ, marketing_doc)}")
    print()


if __name__ == "__main__":
    main()
