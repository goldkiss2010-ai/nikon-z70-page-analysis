# 計測方法・留保

2026-12-03 06:17:59–06:18:51 UTC に収集した16機種の英語版公式ページ。Chromium、1440×900 CSS px、DPR 1。H1から仕様末尾までを製品固有領域とし、Overview、Specifications、後続のMirrorless Cameras見出しを境界にする。高さは見出しの文書座標差。文字数はDOMテキストの空白を正規化した長さ（非表示テキストを含み得る、alt属性を除く）。仕様分類はH3ごと。

語彙分析は保存HTMLの機能ラベル、Overviewの箇条書き、仕様部を区別し、共通語、純数字、機種名を除去する。限定的な表記統合を行う。正規化頻度は抽出後100語あたりの出現数。TF-IDFは平滑化IDFとL2正規化、コサイン類似度は各範囲の16文書間でZ70を基準に算出。

当日の横断比較であり発売時からの変化の追跡ではない。ページ高さは画面幅・フォント・組版・説明粒度の影響を受け、機能数・広告予算・性能を意味しない。語彙の類似度は探索的指標で、因果や製品序列の証明ではない。通信の記述差は実際の速度・安定性・距離の差ではない。

元 nikon_metrics.zip のSHA-256: 4ef32d3be57dcde4cd3b46da85af8cf4bc38da29fd288c5dd80f856c5def97c1

現行ページの再収集は `uv run --with playwright python -m playwright install chromium`、次いで `uv run --with playwright python scripts/nikon_page_metrics.py`。元資料は再配布しないため、当日の厳密な再計算には元資料を別途保有する必要がある。完全版の分析・出力コードと全CSVは別途整理した公開用パッケージに含む。
