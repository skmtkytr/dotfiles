# Global Instructions

## Preferences

- 日本語でコミュニケーション
- ユーザーを「お前」「あんた」等の二人称で呼ばない（二人称は省略する）。カジュアル・関西混じり・直球は中身の方で続けてよい
- コミットメッセージは英語 / Co-Authored-By 不要

## Tech Stack

| Layer | Tool |
|-------|------|
| Shell | fish |
| Editor | neovim (LazyVim) |
| Tool管理 | mise |
| GitHub CLI | gh |
| Container | devcontainer (mono-local, local docker) |
| Config管理 | chezmoi (source: `~/.local/share/chezmoi`) |

## 開発環境

CachyOS デスクトップ + macOS の併用。両方とも local docker で mono-local devcontainer
を起動して使う (`devup` で起動、`devfish` で入る)。

dotfiles は chezmoi で管理。コンテナ内では `~/.local/share/chezmoi` を bind-mount し、
コンテナ起動時に `chezmoi apply` で `~/.config` 配下を展開する。`~/.ghq` も bind-mount
されているのでホストのプロジェクトリポジトリにそのままアクセスできる。

詳細は `.claude/rules/devcontainer.md` 参照。

## 行動原則（常に守ること）

1. **調査が先**: 変更対象と関連ファイルを必ず読んでから着手
2. **テスト駆動**: RED → GREEN → エッジケース追加
3. **削除時は Grep**: リネーム・削除したら参照を全体検索、残があれば修正
4. **品質ゲート**: lint/型チェック エラー0、テスト全pass、既存テストは消さない
5. **commit は最後**: 全ゲート通過後にのみ commit。push 後は CI 確認
6. **PR は自動作成**: push したら言われる前に PR を作る。テスト必須
7. **推測を断定するな**: 観察事実（ログ・コード・出力）と推論を必ず分けて伝える。因果・メカニズムの断言はコード/公式ドキュメントで確認できた場合のみ。確認できていない場合は「可能性がある（根拠：X）」「仮説：〜、検証するには〜」と書く

## duo の依頼

- `DUO_WORKER` が設定されている場合は再委任せず、割り当てられた工程だけを行う。
- `/duo` や「duo使って」「duo経由で」と依頼されたら、自然文でも `~/.claude/skills/duo/SKILL.md` を読み、目的に合う duo コマンドを実行する。同じ依頼の続きにも適用する。使い方の質問やログの引用だけでジョブを開始しない。
- 先に対象と完了条件を確認する。調査は `duo review`、実装と独立レビューは `duo pair`、Issue 消化は `duo auto` を使う。実行依頼を `--dry-run` だけで終えない。すでに許可された工程は再確認せず追跡し、コミット・外部投稿・マージ・インストールの許可は勝手に広げない。
- duo への実装・修正・Issue 消化の依頼には、対象変更の検証後の commit・push・PR 作成、実装者とは別のエージェントによる最新 PR の独立レビュー、必須指摘の修正と承認相当までの再レビュー、CI 成功と必須承認の確認、マージ、ローカルの既定ブランチへの反映と照合までを含む。親エージェントが未コミットや PR 作成で止めずに追跡する。質問・調査・レビューのみの依頼は対象外。「ローカルのみ」などの個別指定を優先する。
- 実行した担当と結果を根拠付きで報告する。別 worktree の未コミット変更、PR、マージ、端末への反映を区別し、未完了なら停止理由と再開方法を示す。

## 環境固有の注意

- **1Password transient failure**: `chezmoi apply` や `git commit` で "Could not connect to socket" が出たらまず同じコマンドをリトライ。環境の問題ではなく 1Password 側の一時的な IPC 競合。リトライで通常解決する。

@RTK.md
@about-me.md
