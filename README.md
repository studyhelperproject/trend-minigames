# TrendMiniGames Studio — 無料Web診断・シミュレーター & HTML5ミニゲーム集

**本番ポータル (GitHub Pages)**: https://studyhelperproject.github.io/trend-minigames/

登録不要・ブラウザ完結・固定費ゼロで動作する、日本の個人向け **実用計算・診断Webツール（5本）** と **HTML5ブラウザミニゲーム（23本・14ジャンル）** の静的サイト＆ジェネレータ (`factory.py`) です。

---

## 1. 無料Web計算・診断シミュレーター（`/tools/`）

1. **高配当株・新NISA「月3万・月10万円」配当生活シミュレーター**  
   👉 https://studyhelperproject.github.io/trend-minigames/tools/dividend-fire-simulator/
2. **新NISA・テンバガー資産推移＆急騰テーマ株診断シミュレーター**  
   👉 https://studyhelperproject.github.io/trend-minigames/tools/stock-theme-analyzer/
3. **フリーWi-Fi危険度＆ブラウザ通信セキュリティ露出チェッカー**  
   👉 https://studyhelperproject.github.io/trend-minigames/tools/vpn-security-checker/
4. **月額サブスク無駄遣い電卓＆固定費削減シミュレーター**  
   👉 https://studyhelperproject.github.io/trend-minigames/tools/subsc-vpn-cost-calculator/
5. **年間推し活予算・ランダム被り損失チェッカー（推し活電卓）**  
   👉 https://studyhelperproject.github.io/trend-minigames/tools/oshikatsu-goods-calculator/

---

## 2. 無料HTML5ブラウザゲーム（`/games/`・全23本 / 14エンジン）

コマンドRPG、落ち物合体パズル（スイカ風）、2048、ブロック崩し、マインスイーパー、リバーシ、インベーダー、マッチ3、スネーク、フロッガー等を単一HTMLビルド＋Web AudioシンセBGM付きで公開しています。

👉 ゲーム一覧を見る: https://studyhelperproject.github.io/trend-minigames/

---

## 3. ビルド・検証CLI (`factory.py`)

```powershell
# 全Webツール(5本)・全ミニゲーム(23本)・PNG OGP(29枚)・SEOファイルをビルド (dist/ & docs/)
python factory.py build
```

- 計測基盤: **Cloudflare Web Analytics**（全ページビーコン＋イベント計測＋MCP GraphQL分析）
- サイトマップ: `sitemap.xml` / `sitemap.txt` / `rss.xml` / `llms.txt`（全29 URL自動生成）
