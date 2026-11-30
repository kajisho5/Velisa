# roadmap-steps

ダッシュボード「ロードマップの全ステップ」のデータを作るスクリプト。
各リポジトリの main にある `ECOSYSTEM_ROADMAP.md` のチェックボックスを、1 ステップ 1 行の JSON にまとめる。

```sh
python3 dashboard/roadmap-steps/roadmap-steps.py -o roadmap_steps.json [repo#step ...]
```

- 引数の `repo#step` は、いまエージェントが作業中のステップ（状態が「進行中」になる）。
- 読むのは `gh api`（REST）だけ。対象リポジトリと部門は `config.json` の `repos`。
- 状態: `[x]` は完了。未チェックの行は、引数にあれば進行中、行に `*deferred*` があれば保留、`config.json` の `awaiting_check` にあれば確認待ち、それ以外は未着手。
- phase: `config.json` の `v1` にあるキーは v1（2026-11-05 の洗い出しより前からあるステップ）、それ以外は v2。
- 取得に失敗したリポジトリがあると、終了コード 1 で標準エラーに `FAILED` を出す。
