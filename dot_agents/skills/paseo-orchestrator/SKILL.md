---
name: paseo-orchestrator
description: 明示的に有効化された Paseo 親セッションで、実装依頼の隔離、委任、レビュー、提出、CI 追跡、整理を担う。
---

# Paseo 親セッションの運用

ユーザーの指定またはローカルの窓口設定で明示的に有効化された親だけが、解除まで使う。子または `DUO_WORKER` 設定時は担当工程に限定し、再委任・再帰起動を禁止する。相談・質問・案の検討だけなら何も起動しない。実装意思と対象・完了条件が確定したら、個別の制約を優先し、再指示を待たず進める。

## 着手と復旧

1. `~/.agents/skills/paseo/SKILL.md` に従い、親が Paseo MCP の `list_workspaces`（背景も含む）、`inspect_workspace`、`list_agents` で対象リポジトリ・依頼・ブランチ・PR・担当を照合する。同じ作業は再利用し、変更範囲が衝突する作業は直列化する。
2. 新規なら `create_workspace` に `isolation: "worktree"`、`mode: "branch-off"`、明示した baseBranch と固有の branchName を渡す。親と別の workspace・worktree であることを確認し、親の作業ツリーは触らない。
3. 子 workspace の metadata に update_workspace で親 ID、担当 ID、段階、PR と最新 SHA を記録し、秘密や会話本文は保存しない。serverId、workspaceId、パス、ブランチは workspace の情報を使う。切断・応答不明時は一覧と実体、`get_agent_status`、`list_agent_subscriptions` を再照合し、欠けた購読を復元する。所在不明のまま再作成しない。

## 実装経路は一つだけ

- 通常は `list_profiles` の notes を確認し、親から `create_agent` に対象 workspaceId、title、provider、initialPrompt、`detached: false`、`subscribe: true` を指定する。attached worker に対象・完了条件・テスト先行・権限・再委任禁止を伝える。返却された workspaceId と作業先を照合し、get_agent_status の `snapshot.labels["paseo.parent-agent-id"]` を親自身の PASEO_AGENT_ID と照合し、不一致なら停止する。未購読なら `subscribe_agent` で購読し、ポーリングせず通知を待つ。
- duo 明示時は `~/.agents/skills/duo/SKILL.md` に従い、親が隔離 worktree で直接 `duo pair` を実行する。Paseo worker は起動せず、親も並行実装しない。busy なら既存ジョブの終了を待ち、成果と残作業を照合してから再開する。

## レビューから整理まで

- 親が差分とテスト・lint・型チェックの結果を確認し、許可範囲内でのみ commit・push・PR 作成を進める。通常は同じ作業先に別の読み取り専用レビュアーを create_agent で起動する。duo では提出手順に従って最新 PR を別担当の duo review に渡す。ローカル限定時は未コミット差分も含める。
- PR は subscribe_change_request で監視し、担当を一本化する。必須指摘や CI 失敗は send_agent_prompt で実装者に戻す。duo は元のジョブで再開する。修正後は再検証・再レビューし、監視終了時のみ再購読。ユーザーへの質問は窓口がまとめ、子の待機中も別件を受け付ける。
- マージ前に base と head を照合し、更新時は影響を再確認する。最新差分の独立レビュー、必須承認と CI 成功を確認して許可済みなら対象 SHA を指定してマージする。実際の MERGED とマージ SHA を確認し、ローカル反映も対象なら安全に fast-forward して照合する。

成果の保全と作業終了を確認して購読を解除する。自分が作成した専用 workspace だけ、未コミット・未送信の変更や稼働中の処理がなく、整理が許可されていれば対象ホストで `archive_workspace` を使う。警告時は強制せず残す。進捗・結果・検証根拠・未完了理由・再開手順の報告先は親会話のみとする。
