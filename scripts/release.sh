#!/bin/bash

# JaPy 自動リリーススクリプト
# 使用方法: ./scripts/release.sh [patch|minor|major|tag]
#
# patch: パッチバージョンアップ (0.1.1 → 0.1.2)
# minor: マイナーバージョンアップ (0.1.1 → 0.2.0)
# major: メジャーバージョンアップ (0.1.1 → 1.0.0)
# tag:   現在のバージョンにタグのみ追加（既存のタグは作り直しません）
#
# このスクリプトは以下の処理を順番に実行します:
#   1. 作業ディレクトリがクリーンか確認し（未追跡ファイルも含む）、最新のコードを取得
#   2. リリース前チェック（ruff、マッピング検証、サンプルの実行）
#   3. pyproject.toml のバージョン番号と uv.lock を更新
#   4. パッケージをビルドして twine check
#   5. TestPyPI または PyPI に公開（選択式）
#   6. バージョン変更をコミットして Git タグを作成
#   7. 正式PyPIに公開できた場合のみ、ブランチとタグをリモートにプッシュ
#
# 公開前に失敗・中断した場合は pyproject.toml と uv.lock を元に戻します。
#
# 前提条件: uv, pyproject-build (pip install build), twine がインストール済みであること
# 注意: main/master ブランチ以外から実行する場合は確認プロンプトが表示されます

set -e  # エラーが発生したら即座に終了

# 色の定義
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 色付きメッセージを出力する関数群
print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# パラメータをチェック
if [ $# -eq 0 ]; then
    print_error "バージョンタイプまたはアクションを指定してください"
    echo "使用方法: $0 [patch|minor|major|tag]"
    echo "  patch/minor/major: 新しいバージョンをリリース"
    echo "  tag: 現在のバージョンにタグを追加"
    exit 1
fi

VERSION_TYPE=$1

# バージョンタイプを検証
if [[ ! "$VERSION_TYPE" =~ ^(patch|minor|major|tag)$ ]]; then
    print_error "無効なバージョンタイプ: $VERSION_TYPE"
    echo "サポートされているタイプ: patch, minor, major, tag"
    exit 1
fi

# gitリポジトリかどうかをチェック
if ! git rev-parse --git-dir > /dev/null 2>&1; then
    print_error "現在のディレクトリはgitリポジトリではありません"
    exit 1
fi

# uvコマンドが利用可能かチェック
if ! command -v uv > /dev/null 2>&1; then
    print_error "uvコマンドが見つかりません。uvをインストールしてください: https://docs.astral.sh/uv/getting-started/installation/"
    exit 1
fi

# 現在のバージョンを取得
CURRENT_VERSION=$(grep -E '^version = ' pyproject.toml | sed 's/version = "\(.*\)"/\1/')

# タグのみの場合の特別処理
if [ "$VERSION_TYPE" = "tag" ]; then
    print_info "現在のバージョン $CURRENT_VERSION にタグを追加します..."

    # 既存のタグは作り直さない（公開済みのパッケージとタグの中身がずれるため）
    if git rev-parse -q --verify "refs/tags/v$CURRENT_VERSION" > /dev/null \
        || git ls-remote --exit-code --tags origin "refs/tags/v$CURRENT_VERSION" > /dev/null 2>&1; then
        print_error "タグ v$CURRENT_VERSION は既に存在します"
        echo "公開済みのバージョンのタグは作り直せません。修正は新しいバージョンとしてリリースしてください"
        exit 1
    fi

    # 新しいタグを作成
    print_info "Gitタグ v$CURRENT_VERSION を作成中..."
    git tag -a "v$CURRENT_VERSION" -m "Release version $CURRENT_VERSION"

    # リモートリポジトリにプッシュ
    print_info "タグをリモートリポジトリにプッシュ中..."
    git push origin "v$CURRENT_VERSION"

    print_success "🎉 タグ v$CURRENT_VERSION が作成されました！"
    exit 0
fi

# ビルドと公開に使うコマンドが利用可能かチェック
for cmd in pyproject-build twine; do
    if ! command -v "$cmd" > /dev/null 2>&1; then
        print_error "$cmd コマンドが見つかりません（pyproject-build は build パッケージに含まれます）"
        exit 1
    fi
done

print_info "$VERSION_TYPE バージョンリリースフローを開始します..."

# 作業ディレクトリがクリーンかどうかをチェック（未追跡ファイルも含む）
if [ -n "$(git status --porcelain)" ]; then
    print_error "作業ディレクトリにコミットされていない変更または未追跡のファイルがあります"
    echo "コミット・削除するか、.gitignore に追加してから再実行してください"
    git status --short
    exit 1
fi

# main/masterブランチにいるかチェック
CURRENT_BRANCH=$(git branch --show-current)
if [[ "$CURRENT_BRANCH" != "main" && "$CURRENT_BRANCH" != "master" ]]; then
    print_warning "現在main/masterブランチにいません (現在: $CURRENT_BRANCH)"
    read -p "続行しますか? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_info "リリースがキャンセルされました"
        exit 0
    fi
fi

# 最新のコードを取得（ローカルとリモートが分岐している場合は中断）
print_info "最新のコードを取得中..."
git pull --ff-only origin "$CURRENT_BRANCH"

# リリース前チェック（何も変更する前に実行）
print_info "リリース前チェックを実行中..."
uv run ruff check .
uv run ruff format --check .
uv run japy --validate
for mode in --nostrict --strict; do
    uv run japy --input=japy/サンプル/ジャパイ.japy --execute --noshow "$mode" > /dev/null
done
print_success "リリース前チェックに成功しました"

print_info "現在のバージョン: $CURRENT_VERSION"

# セマンティックバージョニングに基づく新しいバージョン番号を計算
IFS='.' read -ra VERSION_PARTS <<< "$CURRENT_VERSION"
MAJOR=${VERSION_PARTS[0]}
MINOR=${VERSION_PARTS[1]}
PATCH=${VERSION_PARTS[2]}

# バージョンタイプに応じてバージョン番号を更新
case $VERSION_TYPE in
    "patch")
        PATCH=$((PATCH + 1))  # バグ修正: z を +1
        ;;
    "minor")
        MINOR=$((MINOR + 1))  # 新機能: y を +1, z を 0 にリセット
        PATCH=0
        ;;
    "major")
        MAJOR=$((MAJOR + 1))  # 重大な変更: x を +1, y と z を 0 にリセット
        MINOR=0
        PATCH=0
        ;;
esac

NEW_VERSION="$MAJOR.$MINOR.$PATCH"
print_info "新しいバージョン: $NEW_VERSION"

# 同じバージョンのタグが既にあれば中断
if git rev-parse -q --verify "refs/tags/v$NEW_VERSION" > /dev/null; then
    print_error "タグ v$NEW_VERSION は既に存在します"
    exit 1
fi

# リリースを確認
print_warning "バージョン $CURRENT_VERSION → $NEW_VERSION をリリースします"
read -p "続行を確認しますか? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    print_info "リリースがキャンセルされました"
    exit 0
fi

# ここから先で失敗・中断したときの後始末
#   bumped:    バージョンを書き換えただけ → pyproject.toml と uv.lock を元に戻す
#   published: 正式PyPIに公開済み → 戻せないので、残りの手順を表示する
#   committed: コミットとタグまで作成済み → プッシュの手順を表示する
STAGE=""
on_exit() {
    local status=$?
    [ $status -eq 0 ] && return
    case $STAGE in
        bumped)
            print_warning "公開前に中断したため、pyproject.toml と uv.lock を元に戻します"
            git checkout -- pyproject.toml uv.lock
            ;;
        published)
            print_error "PyPI には $NEW_VERSION を公開済みですが、コミットとタグの作成が完了していません"
            echo "  git add pyproject.toml uv.lock"
            echo "  git commit -m \"Bump version: $CURRENT_VERSION → $NEW_VERSION\""
            echo "  git tag -a v$NEW_VERSION -m \"Release version $NEW_VERSION\""
            echo "  git push --atomic origin $CURRENT_BRANCH v$NEW_VERSION"
            ;;
        committed)
            print_error "コミットとタグは作成済みですが、プッシュが完了していません"
            echo "  git push --atomic origin $CURRENT_BRANCH v$NEW_VERSION"
            ;;
    esac
}
trap on_exit EXIT

# バージョン番号を更新
print_info "バージョン番号を更新中..."
STAGE=bumped
sed -i.bak "s/^version = \"$CURRENT_VERSION\"/version = \"$NEW_VERSION\"/" pyproject.toml
rm -f pyproject.toml.bak
if ! grep -q "^version = \"$NEW_VERSION\"" pyproject.toml; then
    print_error "pyproject.toml のバージョン番号を更新できませんでした"
    exit 1
fi

# uv.lockファイルを更新（pyproject.tomlの変更を反映）
print_info "uv.lockファイルを更新中..."
uv lock

# ビルドファイルを削除
print_info "ビルドファイルを削除中..."
rm -rf dist/ build/ ./*.egg-info/

# パッケージをビルド
print_info "パッケージをビルド中..."
pyproject-build

# パッケージ品質をチェック
print_info "パッケージ品質をチェック中..."
twine check dist/*

# 公開先を選択（プッシュは正式PyPIに公開できた場合のみ）
print_warning "PyPIに公開しますか？"
echo "1) TestPyPIに公開 (テスト環境での検証用。コミットとタグはローカルにのみ作成)"
echo "2) 正式PyPIに公開 (本番環境、全世界に公開。成功したらリモートにプッシュ)"
echo "3) 公開をスキップ (コミットとタグはローカルにのみ作成)"
echo "それ以外のキー: キャンセル (変更を元に戻す)"
read -p "選択してください (1/2/3): " -n 1 -r
echo

case $REPLY in
    1)
        print_info "TestPyPIに公開中..."
        twine upload --repository testpypi dist/*
        print_success "TestPyPIに公開されました: https://test.pypi.org/project/japy-lang/$NEW_VERSION/"
        PUSH=false
        ;;
    2)
        print_info "正式PyPIに公開中..."
        twine upload dist/*
        STAGE=published
        print_success "PyPIに公開されました: https://pypi.org/project/japy-lang/$NEW_VERSION/"
        PUSH=true
        ;;
    3)
        print_info "公開をスキップしました"
        PUSH=false
        ;;
    *)
        print_info "リリースがキャンセルされました"
        exit 1
        ;;
esac

# 変更をコミットしてタグを作成
print_info "バージョン変更をコミット中..."
git add pyproject.toml uv.lock
git commit -m "Bump version: $CURRENT_VERSION → $NEW_VERSION"

print_info "Gitタグを作成中..."
git tag -a "v$NEW_VERSION" -m "Release version $NEW_VERSION"
STAGE=committed

if [ "$PUSH" = true ]; then
    # ブランチとタグを一度にプッシュ（片方だけ反映されることを防ぐ）
    print_info "リモートリポジトリにプッシュ中..."
    git push --atomic origin "$CURRENT_BRANCH" "v$NEW_VERSION"
    STAGE=""
    print_success "🎉 リリースフローが完了しました！"
else
    STAGE=""
    print_warning "コミットとタグはローカルにのみ作成しました（まだプッシュしていません）"
    echo "正式PyPIに公開したら、次のコマンドで仕上げてください:"
    echo "  twine upload dist/*"
    echo "  git push --atomic origin $CURRENT_BRANCH v$NEW_VERSION"
fi

print_info "新しいバージョン: $NEW_VERSION"
print_info "Gitタグ: v$NEW_VERSION"

exit 0
