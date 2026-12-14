# JaPy VS Code Extension Installation Guide

## 前提条件

1. **Node.js** (v22以上)
2. **npm** (Node.jsに含まれています)
3. **Visual Studio Code**
vsce（`@vscode/vsce`）と TypeScript は devDependencies に含まれているため、`npm install` で一緒にインストールされます。

## インストール手順

### 1. 依存関係のインストール

```bash
# プロジェクトの依存関係をインストール（vsce と TypeScript を含む）
npm install
```

### 2. 拡張機能のビルド

#### 自動ビルド（推奨）
```bash
# ビルドスクリプトを実行可能にする
chmod +x build.sh

# ビルド実行
./build.sh
```

#### 手動ビルド
```bash
# 拡張機能の検証
npx vsce ls

# パッケージ作成
npx vsce package
```

### 3. VS Codeへのインストール

#### 方法1: コマンドライン
```bash
# 生成された.vsixファイルをインストール
code --install-extension japy-language-support-*.vsix
```

#### 方法2: VS Code UI
1. VS Codeを開く
2. `Ctrl+Shift+P` (Mac: `Cmd+Shift+P`) でコマンドパレットを開く
3. "Extensions: Install from VSIX..." を選択
4. 生成された `.vsix` ファイルを選択

### 4. 動作確認

1. 新しいファイルを作成し、`.japy` 拡張子で保存
2. JaPyコードを書いて構文ハイライトとコード補完を確認

## トラブルシューティング

### 問題: vsce が見つからない
```bash
# プロジェクトの依存関係を入れ直す
npm install
```

古い `vsce` パッケージ（`npm install -g vsce`）は非推奨です。グローバルに入っている場合は `npm uninstall -g vsce` で削除してください。

### 問題: 構文ハイライトが動作しない
1. VS Codeを再起動
2. ファイルの言語モードが "JaPy" になっているか確認
3. 右下の言語表示をクリックして "JaPy" を選択

### 問題: コード補完が動作しない
1. VS Codeを再起動
2. 拡張機能が正しくインストールされているか確認
3. Developer Consoleでエラーを確認 (`Help` > `Toggle Developer Tools`)
4. TypeScriptコンパイルエラーがないか確認: `npm run compile`

### 問題: 日本語文字が正しく表示されない
1. VS Codeの設定で適切なフォントを選択
   - 推奨: "Consolas", "Yu Gothic UI", "Meiryo"
2. エンコーディングがUTF-8になっているか確認

## 開発者向け

### マーケットプレイスへの公開
```bash
# 初回公開
npx vsce publish

# バージョンアップ公開
npx vsce publish patch  # 0.0.1 -> 0.0.2
npx vsce publish minor  # 0.1.0 -> 0.2.0
npx vsce publish major  # 1.0.0 -> 2.0.0
```

### デバッグ
1. VS Codeで拡張機能フォルダを開く
2. `F5` を押して新しいExtension Development Hostを起動
3. 新しいウィンドウで `.japy` ファイルをテスト
