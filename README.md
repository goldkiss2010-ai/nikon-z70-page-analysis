# Nikon Z70 — 製品ページの定量分析

ニコンの英語版グローバル製品ページ16機種を比較し、製品の性能そのものではなく、製品がどのように説明されているかを調べた独立の探索的調査です。ニコンの公式調査ではありません。

## 調査資料

| 資料 | 内容 |
| --- | --- |
| [プレゼンテーション](docs/index.html) | 全21枚のHTML版。最終ページにリポジトリへのQRコードとリンクを掲載 |
| [調査記録](RESEARCH_LOG.md) | 仮説とその修正、調査の経緯 |
| [計測方法・留保](METHODOLOGY.md) | 計測範囲・語彙解析・解釈の制限 |
| [ページ計測値（主要項目）](data/pages_summary.csv) | 16機種の高さ・仕様文字数・仕様行数 |
| [仕様分類別の主要計測値](data/sections_summary.csv) | 主要分類および全16機種の通信仕様 |
| [語彙統計](data/nikon_word_statistics.csv) | 10,621件の出現頻度・正規化頻度・TF-IDF |
| [類似度](data/nikon_similarity.csv) | Z70に対するコサイン類似度 |
| [原資料の照合情報](data/source_manifest.csv) | 公式URL・取得時刻・原本HTMLとスクリーンショットのSHA-256 |
| [収集コード](scripts/nikon_page_metrics.py) | Playwrightによるブラウザー計測 |
| [語彙分析コード](scripts/analyze_words.py) | 保存ZIPから語彙統計と類似度を再計算 |

## 調査の概要

取得時点：2026-12-03 15:17:59–15:18:51 JST。Chromium、1440×900 CSS px、DPR=1。

Z70の製品固有部分は13,663px（Z8は10,211px）。違いの中心は製品紹介部ではなく技術仕様部です。Z8に対する仕様部の純増3,860pxのうち、通信（+911px）と記録・ストレージ（+788px）で約44%を説明します。通信の詳細記載は初期Zシリーズにも存在します。組版・情報開示範囲・機能差は区別します。

語彙の頻度やTF-IDF・コサイン類似度は探索的な指標であり、製品の性能・序列・メーカーの意図を直接示すものではありません。

## 再現

```sh
uv run --with playwright python -m playwright install chromium
uv run --with playwright python scripts/nikon_page_metrics.py
```

上記は現時点のページを再収集するコマンドであり、当日のデータと同一になる保証はない。同一の元ZIPを保有する場合、語彙分析は以下で再実行できる。

```sh
uv run --with pandas --with beautifulsoup4 --with lxml --with scikit-learn python scripts/analyze_words.py nikon_metrics.zip reproduced
```

当日の元ZIPに対してこの分析コードを実行し、保存された語彙統計・類似度CSVとバイト単位で一致することを確認した。

## 公開範囲と準備状況

原本HTML・公式画像・スクリーンショットは再配布しません。保存済み原資料が非公開のため、第三者による当日の完全再現には同一原資料が別途必要です。現在は主要計測値と語彙の全統計、収集・語彙分析コードを登録済みです。計測CSV全列・全分類とプレゼン生成・4K出力コードは、別途作成した完全版パッケージに含まれ、リポジトリへの追加は未完了です。ライセンスは別途決定するまで保留します。
