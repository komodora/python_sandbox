# 認可

このディレクトリには、素の Python で書いた3つの認可モデルの最小例が含まれています。

## 認可モデル

### 1. RBAC (Role-Based Access Control)

ロールベースのアクセス制御。ユーザーにロールを割り当て、ロールに基づいて権限を決定する認可モデルです。

**特徴:**
- ユーザーにロールを割り当てる
- ロールに対して権限を定義する
- ユーザーは割り当てられたロールに基づいてリソースにアクセスできる
- 権限の管理がシンプルで、ユーザー数の多い組織でも運用しやすい
- 階層的なロール構造（ロールの継承）をサポートする場合もある

### 2. ABAC (Attribute-Based Access Control)

属性ベースのアクセス制御。ユーザー、リソースなどの属性に基づいて権限を決定する認可モデルです。

**特徴:**
- ユーザーの属性を考慮する
- リソースの属性を考慮する
- 環境の属性（時間、場所、デバイスなど）を考慮する場合もある
- 複数の属性を組み合わせた柔軟なポリシー定義が可能
- きめ細かいアクセス制御が実現できるが、ポリシーの複雑さが増す可能性がある

### 3. ReBAC (Relationship-Based Access Control)

関係ベースのアクセス制御。ユーザーとリソース間の関係、またはユーザー間の関係に基づいて権限を決定する認可モデルです。

**特徴:**
- ユーザーとリソース間の直接的な関係（所有者、作成者など）を利用する
- ユーザー間の関係（組織メンバー、チームメンバー、階層関係など）を利用する
- リソース間の関係（親子関係、グループ化など）を利用する場合もある
- ソーシャルネットワークやコラボレーションツールなど、関係性が重要なアプリケーションに適している
- 動的な関係の変化に柔軟に対応できる

## ファイル構成

各認可モデルのディレクトリ (`rbac`, `abac`, `rebac`) には以下のファイルが含まれています:

- `<モデル名>.py`: 認可モデルのポリシーと、認可チェックの関数 `allow` を定義する
- `test_<モデル名>.py`: どのユーザーにどの操作が許可されるかを確かめる学習用テスト

実行は以下のコマンドで行います:

```
uv run pytest src/implementations/authorization -v
```

## 認可モデルの関係性

[Oso公式ドキュメント](https://www.osohq.com/academy/relationship-based-access-control-rebac)によると、RBAC、ABAC、ReBACには以下のような階層関係があります：

<img src="https://cdn.prod.website-files.com/5f1483105c9a72fd0a3b662a/6093f4823b3749ec0a50afa5_TDy-IH54xrFUhzCHY-hpAvqFRTldduafw3uzMJJbq6oxrjkGagg-yU641eR053As3cSgiirDX-_PvVX8itjMV5C-OPVRHtVky8HW34FkEYaS1XqQCr13-sCpsjgrpE9KKCZOguZG.avif" width= "300px" >

## 参考資料

### Oso関連
- [Oso公式ドキュメント](https://docs.osohq.com/)
- [Polar言語リファレンス](https://docs.osohq.com/reference/polar/polar-syntax.html)
- [Oso Academy](https://www.osohq.com/academy)

# 付録

## OPA (Open Policy Agent) について

### 概要

**OPA（Open Policy Agent）**は、オープンソースの汎用ポリシーエンジンです。アプリケーションからポリシーの決定を切り離し、システム全体での統一的なポリシー管理を実現します。

### 主な特徴

1. **ポリシーとアプリケーションの分離**: ポリシーの決定をアプリケーションから分離することで、開発者はビジネスロジックに集中でき、セキュリティやプラットフォームチームは共有ポリシーを一元的に管理できます。

2. **Rego言語**: OPAは独自の宣言型ポリシー言語「**Rego**」を使用します。Regoは「Policy as Code」を実現し、ポリシーのバージョン管理やテストを容易にします。

3. **包括的な監査**: 監査履歴を生成し、コンプライアンスの取り組みをサポートします。

### 参考資料

- [OPA公式ドキュメント](https://www.openpolicyagent.org/docs/latest)
- [Rego言語リファレンス](https://www.openpolicyagent.org/docs/latest/policy-language/)
- [OPA GitHub](https://github.com/open-policy-agent/opa)
