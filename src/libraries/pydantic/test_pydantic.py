import pytest
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
)


class User(BaseModel):
    name: str
    age: int
    tags: list[str] = []


class Test検証と変換:
    def test_型が合う値はそのまま受け取る(self) -> None:
        user = User(name="Alice", age=30)

        assert user.name == "Alice"
        assert user.age == 30

    def test_数字の文字列はintに変換される(self) -> None:
        assert User(name="Alice", age="30").age == 30  # type: ignore[arg-type]

    def test_小数部が0のfloatはintに変換される(self) -> None:
        assert User(name="Alice", age=30.0).age == 30  # type: ignore[arg-type]

    def test_小数部があるfloatはintに変換できずエラーになる(self) -> None:
        with pytest.raises(ValidationError) as exc_info:
            User(name="Alice", age=30.5)  # type: ignore[arg-type]

        assert exc_info.value.errors()[0]["type"] == "int_from_float"

    def test_数値はstrに変換されずエラーになる(self) -> None:
        with pytest.raises(ValidationError) as exc_info:
            User(name=123, age=30)  # type: ignore[arg-type]

        assert exc_info.value.errors()[0]["type"] == "string_type"

    def test_strictモードでは型の変換を行わない(self) -> None:
        class StrictUser(BaseModel):
            model_config = ConfigDict(strict=True)
            age: int

        with pytest.raises(ValidationError) as exc_info:
            StrictUser(age="30")  # type: ignore[arg-type]

        assert exc_info.value.errors()[0]["type"] == "int_type"


class Test検証エラー:
    def test_必須の項目が無いとmissingになる(self) -> None:
        with pytest.raises(ValidationError) as exc_info:
            User.model_validate({"name": "Alice"})

        error = exc_info.value.errors()[0]
        assert error["type"] == "missing"
        assert error["loc"] == ("age",)

    def test_すべての項目のエラーをまとめて報告する(self) -> None:
        with pytest.raises(ValidationError) as exc_info:
            User.model_validate({"name": 1, "age": "x"})

        assert exc_info.value.error_count() == 2
        assert [error["loc"] for error in exc_info.value.errors()] == [
            ("name",),
            ("age",),
        ]


class TestFieldによる制約:
    class Product(BaseModel):
        name: str = Field(min_length=1)
        price: int = Field(ge=0)

    def test_制約を満たす値は受け取る(self) -> None:
        assert self.Product(name="pen", price=0).price == 0

    def test_範囲外の値はエラーになる(self) -> None:
        with pytest.raises(ValidationError) as exc_info:
            self.Product(name="pen", price=-1)

        assert exc_info.value.errors()[0]["type"] == "greater_than_equal"

    def test_空文字はmin_lengthの制約でエラーになる(self) -> None:
        with pytest.raises(ValidationError) as exc_info:
            self.Product(name="", price=100)

        assert exc_info.value.errors()[0]["type"] == "string_too_short"


class Test独自の検証:
    class Account(BaseModel):
        email: str

        @field_validator("email")
        @classmethod
        def normalize(cls, value: str) -> str:
            if "@" not in value:
                msg = "メールアドレスではない"
                raise ValueError(msg)
            return value.lower()

    def test_field_validatorの戻り値が項目の値になる(self) -> None:
        assert self.Account(email="Alice@Example.com").email == "alice@example.com"

    def test_field_validatorでValueErrorを投げるとValidationErrorになる(
        self,
    ) -> None:
        with pytest.raises(ValidationError, match="メールアドレスではない"):
            self.Account(email="alice")


class Testモデルの性質:
    def test_ミュータブルな既定値はインスタンスごとに別のオブジェクトになる(
        self,
    ) -> None:
        alice = User(name="Alice", age=30)
        bob = User(name="Bob", age=25)

        alice.tags.append("admin")

        assert bob.tags == []

    def test_定義していない項目は既定では無視される(self) -> None:
        user = User.model_validate({"name": "Alice", "age": 30, "role": "admin"})

        assert "role" not in user.model_dump()

    def test_extraをforbidにすると定義していない項目はエラーになる(self) -> None:
        class StrictInput(BaseModel):
            model_config = ConfigDict(extra="forbid")
            name: str

        with pytest.raises(ValidationError) as exc_info:
            StrictInput.model_validate({"name": "Alice", "role": "admin"})

        assert exc_info.value.errors()[0]["type"] == "extra_forbidden"

    def test_属性への代入は既定では検証されない(self) -> None:
        user = User(name="Alice", age=30)

        user.age = "thirty"  # type: ignore[assignment]

        assert user.age == "thirty"

    def test_frozenにすると属性に代入できない(self) -> None:
        class Config(BaseModel):
            model_config = ConfigDict(frozen=True)
            debug: bool

        config = Config(debug=False)

        with pytest.raises(ValidationError) as exc_info:
            config.debug = True

        assert exc_info.value.errors()[0]["type"] == "frozen_instance"


class Test変換:
    def test_model_dumpでdictに変換する(self) -> None:
        user = User(name="Alice", age=30)

        assert user.model_dump() == {"name": "Alice", "age": 30, "tags": []}

    def test_model_dump_jsonでJSON文字列に変換する(self) -> None:
        user = User(name="Alice", age=30)

        assert user.model_dump_json() == '{"name":"Alice","age":30,"tags":[]}'

    def test_model_validate_jsonでJSON文字列から作る(self) -> None:
        user = User.model_validate_json('{"name": "Alice", "age": 30}')

        assert user == User(name="Alice", age=30)

    def test_同じ値を持つモデルは等しい(self) -> None:
        assert User(name="Alice", age=30) == User(name="Alice", age=30)
