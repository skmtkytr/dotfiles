---
name: paseo-orchestrator
description: 明示的に有効化された Paseo 親セッションで、実装依頼の隔離、委任、レビュー、提出、CI 追跡、整理を担う。
---

# Paseo 親セッションの運用

ユーザーまたはローカル設定で明示的に有効化された親だけが、解除まで使う。子や `DUO_WORKER` 設定時は担当工程に限定し、再委任・再帰起動を禁止する。相談・質問・案の検討だけなら実装を始めない。明示された調査やレビューは読み取り専用で行う。実装意思・対象・完了条件が確定したら、依頼・リポジトリごとに操作権限と提出範囲（ローカル、PR、マージ、端末反映）を分け、その範囲で自動委任する。

## 着手と復旧

まず主目的と維持する条件を短く共有する。例えば CI の費用削減なら対象ジョブ・課金単位・基準 run を記録し、テスト範囲を保つ。

1. `~/.agents/skills/paseo/SKILL.md` に従い、親が `list_workspaces`（背景も含む）、`inspect_workspace`、`list_agents` と対象ホストの `git worktree list --porcelain` を照合する。リポジトリ・パス・ブランチ・HEAD・依頼・PR・担当を確認し、同じ作業は再利用、変更範囲が重なる作業は直列化する。
2. 新規なら `create_workspace` に `isolation: "worktree"`、`mode: "branch-off"`、明示した baseBranch と固有の branchName を渡す。親と別の workspace・worktree であることを確認し、親の作業ツリーは触らない。
3. `update_workspace` で子の metadata に親 ID、担当 ID、段階、PR と最新 SHA を記録し、秘密や会話本文は保存しない。serverId、workspaceId、パス、ブランチは workspace の情報を使う。
4. 作成失敗・切断時もまず手順 1 に戻る。残った worktree の差分を保全し、既存のブランチ・作業先・担当から復旧する。`get_agent_status` と `list_agent_subscriptions` で欠けた購読を復元し、所在不明のまま再作成しない。

## 実装経路は一つだけ

- 通常は `list_profiles` の notes を確認し、親から `create_agent` に対象 workspaceId、title、provider、initialPrompt、`detached: false`、`subscribe: true` を指定する。attached worker に対象・完了条件・テスト先行・権限・再委任禁止を伝える。返却された workspaceId と作業先を照合し、get_agent_status の `snapshot.labels["paseo.parent-agent-id"]` を親自身の PASEO_AGENT_ID と照合し、不一致なら停止する。未購読なら `subscribe_agent` で購読し、ポーリングせず通知を待つ。
- duo での実装・独立レビュー時は `~/.agents/skills/duo/SKILL.md` に従い、親が隔離 worktree で直接 `duo pair` を実行する。Paseo worker は起動せず、親も並行実装しない。busy なら既存ジョブの終了を待ち、成果と残作業を照合してから再開する。

## レビューから整理まで

- 親が差分とテスト・lint・型チェックの結果を確認し、許可範囲内でのみ commit・push・PR 作成を進める。通常は同じ作業先に別のレビュアーを create_agent で起動し、対象 SHA、読み取り専用、再委任禁止を明示する。duo では提出手順に従って最新 PR を別担当の duo review に渡す。ローカル限定時は未コミット差分も含める。
- PR ごとに監視担当を一人に絞り、`subscribe_change_request` の購読中は `gh pr checks --watch` や `gh run watch` を併用しない。購読終了時だけ再購読する。必須指摘や CI 失敗は `send_agent_prompt` で実装者に戻し、duo は元のジョブで再開する。
- head 更新後は旧 SHA の承認・CI 結果・計測値を引き継がず、最新差分を再検証・再計測し、独立レビューと必須承認を取り直す。マージ直前に base と head の SHA を再照合し、base が進んだら新しい組み合わせで統合結果を検証する。
- CI 対象外なら発火条件を確認して対象外と記録する。最新の独立レビュー・必須承認・対象 CI の成功を確認し、許可済みなら対象 SHA を指定してマージする。実際の MERGED とマージ SHA を確認し、ローカル反映も対象なら安全に fast-forward して照合する。
- 成果の保全と作業終了を確認して購読を解除する。自分が作成した専用 workspace だけ、未コミット・未送信の変更や稼働中の処理がなく、整理が許可されていれば対象ホストで `archive_workspace` を使う。警告時は強制せず残す。

## 報告と計測

子の質問・報告は親会話に集約し、待機中も別件を受け付ける。実装・レビュー・検証の担当、対象 SHA、検証範囲と結果、未完了の理由と再開手順を示す。

ローカルと CI の実測を分け、対象・実行環境・キャッシュ条件を揃えて比較する。揃わない場合は差を明記し、一度の測定や複数施策の合計から個別の因果を断定しない。CI の消費分数と開始から完了までの経過時間を区別し、推定には根拠を添える。
