# jp-design-skills

Three reusable skills for Japanese slides, print materials and web typography. Includes copy-ready Claude prompts, Canva review guides and a dependency-free Python checker.

日本語のスライド、配布資料、Webページを作るためのスキル集です。「この図は何を数えたのか」「印刷したら見出しだけ前のページに残った」といった制作中の指摘を、次の資料でも使える手順にしました。

[紹介ページ](https://hikaru-sainou.com/jp-design-skills/)では、古本市の案内文を例に、情報の並べ方を比較できます。

**ClaudeとCanvaで始める方は、[5分の導入ガイド](guides/claude-projects-and-canva.md)へ。** プログラムのインストールは不要です。

|作るもの|使うスキル|最初に試すこと|
|---|---|---|
|発表、説明会、提案スライド|[slide-design](skills/slide-design/SKILL.md)|見出しだけで問いから結論までたどる|
|チラシ、A4資料、議事録|[document-layout](skills/document-layout/SKILL.md)|締切と申込先の位置を見比べる|
|ホームページ、LP、記事|[ja-web-typography](skills/ja-web-typography/SKILL.md)|スマホ幅で見出しと行末を見る|

## 導入

### Claude.ai Projects

[指示文](prompts/)から用途に合う一つの全文をプロジェクトの指示欄に貼ります。CanvaのPDFかスクリーンショットを添え、「初参加の人が迷う箇所を3件、直し方と一緒に」と依頼してください。共有できない情報は添付前に除いてください。

### スキル対応の開発環境

`Klyonbcaxap/jp-design-skills`から使いたいスキルを選んで導入できます。

```sh
npx skills add Klyonbcaxap/jp-design-skills
```

手動で導入する場合は取得後、skills 内の必要なフォルダを参照ファイルごと利用環境のスキル置き場にコピーします。

```sh
git clone https://github.com/Klyonbcaxap/jp-design-skills.git
cd jp-design-skills
```

ローカルに一式がある場合は、そのルートで `npx skills add . --list` を使って検出対象を確認できます。ガイド、プロンプト、設定用紙はリポジトリ直下の各フォルダにあります。

### チームの基準を決める

[house-style.md](templates/house-style.md)を複製し、色、書体、口調、よく使うサイズを記入します。プロジェクトの資料に加え、「この設定を参照して」と指定します。会話の指示、プロジェクトの設定、個人の設定、スキルの既定の順で優先します。チーム固有の記入済みファイルは公開対象から外してください。

## Web組版の検査

Python 3.9以上の標準ライブラリだけで動きます。ルートから次を実行します。

```sh
python3 -I skills/ja-web-typography/scripts/check.py site-preview/index.html
python3 -I -B -m unittest discover -s skills/ja-web-typography/tests -v
```

UTF-8のHTMLとCSSを空白区切りで渡します。外部CSSは自動取得せず、引数のCSSを全HTMLに共通で適用して調べます。異なるスタイルのページは別々に検査してください。CSSだけでも使えます。

終了コードは0が要対応なし、1が要対応あり、2が引数や読み込みのエラーです。[確認] は目視で判断します。複雑なCSS構文、JavaScriptによる変更、ブラウザでの最終的な適用状態は判定できません。最後は実際の画面で確認してください。

## 参考・謝辞

slide-craft からはチーム固有のスタイルを切り離す考え方、frontend-design からは目的に沿って外観を選ぶ視点、dads-powerpoint からは資料全体で共通の配置基準を使う考え方を参考にしました。複数スキルの配置は skills CLI で選んで導入できる形にしています。本文・作例・検査コードは自前の制作記録と組版ツールをもとに整えました。

## ライセンス

[MIT License](LICENSE)。利用者が追加する画像や書体の条件は個別に確認してください。
