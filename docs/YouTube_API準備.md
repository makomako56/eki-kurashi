# YouTube チャンネル開設と API の準備（オーナー向け・初回だけ）

作成：2026-12-08（Claude。「法案、3行で頼む。」の手順を駅チャンネル用に書き換え）。所要時間：40〜50分。パソコンで行う（スマホは不可）。
目的：チャンネルを作り、動画工場（GitHub Actions）がそのチャンネルに動画を**予約投稿**できるようにする鍵を作る。

最後にできるもの（3つ）：`クライアントID`、`クライアントシークレット`、`リフレッシュトークン`
これらはパスワードと同じ扱い。チャットやファイルに書かず、手順7でGitHubのSecretsにだけ入れる。

> 他の2チャンネルも同じ手順で登録できる。違うのは Google Cloud のプロジェクト名と、Secrets の名前（AIマネー：ai-money のリポジトリの名前、法案：`KURASHI_YT_*`）だけ。

---

## 手順1：YouTube チャンネルを作る（ブランドアカウント）
1. https://www.youtube.com/ に、**ミライ先生・法案と同じ Google アカウント（Analysis teniss）**でログイン
2. 右上のアイコン →「設定」→「チャンネルを追加または管理する」→「チャンネルを作成」
3. チャンネル名を入れて作成（あとから変更できる）。これで Google アカウントの中に、このチャンネル専用の「ブランドアカウント」ができる
4. YouTube Studio → 設定 → チャンネル → 基本情報で、ハンドル（@〜）を決める
5. 作ったチャンネルの **チャンネルID**（`UC` で始まる文字列。YouTube Studio → 設定 → チャンネル → 詳細設定）を Claude に伝える。チャンネルIDは秘密ではない

## 手順2：Google Cloud のプロジェクトを作る
1. https://console.cloud.google.com/ を開き、手順1と同じ Google アカウントでログイン
2. 画面上部のプロジェクト選択 →「新しいプロジェクト」
3. プロジェクト名：`eki-kurashi`（ai-money・kurashi-kokkai とは**別のプロジェクト**にする。API の1日の上限を分けるため）→「作成」
4. 作成したプロジェクトが選ばれていることを確認

## 手順3：YouTube Data API を有効にする
1. 左メニュー「APIとサービス」→「ライブラリ」
2. 「YouTube Data API v3」を検索して開き、「有効にする」

## 手順4：OAuth 同意画面を設定する
1. 「APIとサービス」→「OAuth 同意画面」（「Google Auth Platform」と表示される場合もある）
2. ユーザーの種類：**外部** →「作成」
3. アプリ名：`eki-kurashi`、ユーザーサポートメール・デベロッパーの連絡先：自分のメール → 保存して次へ
4. スコープ：「スコープを追加」で次の2つを選ぶ → 保存
   - `https://www.googleapis.com/auth/youtube.upload`
   - `https://www.googleapis.com/auth/youtube`（サムネ設定に必要）
5. テストユーザー：自分のメールを追加
6. **公開ステータスを「本番環境」にする**（「アプリを公開」）
   - 「テスト」のままだと、リフレッシュトークンが**7日で失効**し、毎週やり直しになる
   - 自分だけで使う分には Google の審査は不要。ログイン時に「このアプリは確認されていません」と出るが、自分のアプリなので「詳細」→「（安全ではないページ）に移動」で進んでよい

## 手順5：認証情報（OAuth クライアント）を作る
1. 「APIとサービス」→「認証情報」→「認証情報を作成」→「OAuth クライアント ID」
2. アプリケーションの種類：**ウェブ アプリケーション**、名前：`factory`
3. 「承認済みのリダイレクト URI」に次を追加：`https://developers.google.com/oauthplayground`
4. 「作成」→ 表示された **クライアントID** と **クライアントシークレット** を控える（この画面はまた開ける）

## 手順6：リフレッシュトークンを取る（OAuth 2.0 Playground）
1. https://developers.google.com/oauthplayground を開く
2. 右上の歯車（OAuth 2.0 configuration）→「Use your own OAuth credentials」にチェック → 手順5のクライアントIDとシークレットを入れる
3. 左の「Step 1」で、入力欄に次の2つを1行ずつ入れる →「Authorize APIs」
   - `https://www.googleapis.com/auth/youtube.upload`
   - `https://www.googleapis.com/auth/youtube`
4. アカウントの選択で **Analysis teniss → 手順1で作った駅チャンネル**を選び、許可する（**ミライ先生・法案を選ばない**）
5. 「Step 2」→「Exchange authorization code for tokens」→ 表示された **Refresh token** を控える
6. 確認：「Step 3」で Request URI に `https://www.googleapis.com/youtube/v3/channels?part=id,snippet&mine=true` を入れて「Send the request」。結果の `title` が駅チャンネルの名前になっていれば正しい。違うチャンネル名なら 4 からやり直す

## 手順7：GitHub の Secrets に登録する
1. https://github.com/makomako56/eki-kurashi/settings/secrets/actions を開く
2. 「New repository secret」で、次の3つを登録
   | Name | Secret |
   |---|---|
   | `EKI_YT_CLIENT_ID` | 手順5のクライアントID |
   | `EKI_YT_CLIENT_SECRET` | 手順5のクライアントシークレット |
   | `EKI_YT_REFRESH_TOKEN` | 手順6のリフレッシュトークン |
3. 控えたメモは削除する

## 終わったら
Claude に「YouTube の鍵を登録した」とチャンネルIDを伝える。**鍵の値は伝えない**。
動画工場の駅チャンネル用の改修（作業依頼01）が済んだあと、GitHub の「Actions」→「動画工場」→「Run workflow」で `stage=upload_check` を実行し、認証とチャンネルIDの照合だけを確かめる（動画はアップロードしない）。

## うまくいかないとき
- 手順6で「redirect_uri_mismatch」：手順5のリダイレクトURIが一字一句同じか確認
- 「access_denied」：手順4のテストユーザーに自分が入っているか、公開ステータスを確認
- チャンネルが選べない：手順1でチャンネルを作成済みか確認
- upload_check で「チャンネルIDが一致しません」：手順6の4で別のチャンネルを選んでいる。手順6をやり直し、新しい Refresh token で `EKI_YT_REFRESH_TOKEN` だけを更新する（「Update secret」）
