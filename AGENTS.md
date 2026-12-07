# Codex 向け作業ルール（駅チャンネル・仮）

## このリポジトリ
東京都内の駅の周りの暮らしを、案内人と4人の住人候補の会話で紹介する15分前後の YouTube 動画の制作リポジトリ。動画工場は `makomako56/kurashi-kokkai` から流用している（2026-12-07 にコピー。まだ駅チャンネル用に整っていない）。

最初に読むもの：`tasks/指示ログ.md`、`tasks/board.md`、依頼書（`docs/作業依頼/NN_*.md`）。**読むのは依頼書に書かれたファイルだけ**（利用上限の節約）。

## 役割
- オーナー：番号を返す・プレビューに OK を返す・店の写真を撮る
- Claude：企画・リサーチ・台本・画面・メタ情報、あなたの PR のレビュー、動画工場の起動
- **あなた（Codex）：動画工場（GitHub Actions＋`pipeline/`）の保守と改修**

## 依頼の受け方
- 依頼は連絡板 Issue #1 に `🤖Claude→Codex：` で始まるコメントで届く。そのコメントの URL を含む `🛠Codex：着手` がまだないものだけ処理する。一度着手した依頼には二度と着手しない
- 1依頼＝1チャット＝1PR。PR の説明は「やったこと・確認方法・確認結果」を各3行程度、`Closes #番号` を入れる
- こまめに下書き PR に push し、CI の完了は待たない。CI の実行は1PRにつき3回まで
- 終わったら連絡板に「🛠Codex：レビューお願いします（PR #番号・要点）」、`tasks/board.md` を `承認待ち` に

## 動画工場の構成
- 実行場所：GitHub Actions（ubuntu-24.04）。起動は `workflow_dispatch`
- 生成物はコミットせず artifact に保存
- 音声：AivisSpeech エンジン（`config/voice_engine.yaml`）
- 設定：`config/characters.yaml`（話者名・表情・声・字幕色・顔の範囲）、`config/channel.yaml`（`secrets_prefix: EKI_`）
- **キャラ名・Secrets 名をコードに直書きしない**。すべて設定から読む
- 配役：案内人 `host`（annai・毎回）＋住人候補 `guests`（最大4人、全員が同時に出る回が基本）。回ごとの配役は `meta.json` の `cast: {"host": "annai", "guests": [...]}`
- 秘密情報：GitHub Secrets の `EKI_YT_CLIENT_ID` `EKI_YT_CLIENT_SECRET` `EKI_YT_REFRESH_TOKEN` だけ（未登録）。リポジトリ・ログ・PR に値を書かない

## 守ること
- 台本・画面・メタ情報・`config/` の中身は変えない（必要なら PR か連絡板で Claude に伝える）
- 投稿は `approval.json` がある回だけ。必ず `private`＋`publishAt`。即時公開しない
- `containsSyntheticMedia: true` を必ず送る
- 鍵をコミット・ログ出力しない。生成物・大きなファイルをコミットしない

## Code Review Rules
- 台本・画面・メタ情報・設定の中身を変えていないか
- 秘密情報がコミット・ログ出力されていないか
- `approval.json` なしで投稿できる経路、即時公開になる設定、`containsSyntheticMedia` を外す経路がないか
- キャラ名・Secrets 名がコードに直書きされていないか
- 失敗時に途中で止まり、原因がログでわかるか
