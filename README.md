# 連理 クラウド版

パソコンを切っていても、GitHubのサーバーが30分間隔（日本時間毎時07分・37分を目安）で公式公開ページを閲覧します。投票・ログイン操作は行いません。GitHub Actionsの混雑によって遅延・欠測が発生することがあります。

## 初回設定
1. GitHubにログインし https://github.com/new から `renri-tracker` という新規リポジトリを作成します。無料構成はPublic（公開）を想定しています。コード、記録、作品URLおよびダッシュボードは誰でも閲覧できるので、非公開希望ならこの構成を使わないでください。個人情報・パスワードは含めないでください。
2. このZIPを展開し、**renri_cloudの中身**をリポジトリ直下にアップロードしコミットします。隠しフォルダ `.github/workflows/collect.yml` も必須です。ブラウザアップロードで入らない場合、Add file > Create new file で `.github/workflows/collect.yml` を作り、同名ファイルの内容を貼り付けます。空の `site` は不要です。
3. Settings > Pages > Build and deployment > Source を **GitHub Actions** に変更します。Settings > Actions > General でActionsが許可されていることを確認します（必要なら権限設定を確認）。
4. Actions > Record Renri likes and publish dashboard > Run workflow で初回実行。成功したら Settings > Pages に表示されるURLをスマホで開きます。2回目以降は定期実行。URLは通常 `https://ユーザー名.github.io/renri-tracker/` です。

## 初回取得が失敗した場合
公式ページの現行HTMLは作成環境から確認できていません。公開ページで「連理」と明示的ないいね数が見つからない場合、誤った値は保存せず取得失敗と表示します。ブラウザの開発者ツールでいいね数の表示要素を確認できた場合のみ、Settings > Secrets and variables > Actions > Variables > New repository variable に `LIKES_SELECTOR` とそのCSSセレクタを設定してください。自動閲覧が禁止されている場合やアクセス制限がある場合は利用せず、許可を得てください。アクセス制限の回避機能はありません。

## 機能
累積いいねの実測、30分増減、24時間帯別平均・累計、薄い破線の締切予測、順位、CSV。初期は空データ。過去の値は遡って取得できません。予測は単純な線形推計です。締切は2026-12-24 23:59 JST（翌日0:00から取得停止）に設定しています。終了後は Actions > ワークフローのメニュー > Disable workflow で定期実行を停止してください。
