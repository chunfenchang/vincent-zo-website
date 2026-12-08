# Vincent Zo 個人官網
本目錄就是唯一的網站工作區。內容和共用版型是維護來源，`dist/` 是可重建的靜態結果，不要手改或提交。開發與正式發布不依賴舊平台、Node 或登入後台。

## 更新什麼、改哪裡
- `content/pages/`：首頁、關於與原有分類頁。每頁的 `page.json` 放網址與 SEO 標題、摘要，`body.html` 放內容。
- `content/projects/`：每件作品一個資料夾。比照同分類的案例新增，更新網址、圖文、署名及 `portfolio_*` 欄位。作品總覽與分類列表會重建；原案例內的前後篇導覽是編輯內容，要調整順序時也要更新。
- `content/blog/`：每篇文章一個資料夾，放 `body.html`（不含 h1）與 `page.json`，例如 `{"route":"/blog/my-note/","title":"文章標題","description":"文章摘要","date":"2026-12-08","draft":true}`。發布時改為 false。沒有文章時仍顯示部落格頁。
- `content/services/`：待服務確認後才新增，格式同文章，網址用 `/services/代稱/`。尚無服務時合作洽談直接開 Email。
- `assets/`：圖片、影片、履歷、樣式與作品篩選程式。`templates/`：共用頁框、作品與文章列表。`site.json`：站名、正式網域與聯絡設定。

## 預覽與發布
在本目錄使用 Python 3.9+，不需安裝第三方套件。
```sh
python3 build.py --out dist
python3 -m http.server 4188 --bind 127.0.0.1 --directory dist
```
建置目前只接受不存在的輸出目錄，以免覆寫其他檔案。重建前先停止預覽，確認 `dist/` 僅含上次的建置結果後移到垃圾桶，再執行上面指令。正式版將建置指令改為 `python3 build.py --origin https://你的正式網域 --out dist`；檢查後上傳 `dist/` 內的內容至網域根目錄。未指定正式網域時為 noindex；正式建置會產生 canonical 和 sitemap.xml。

## 版本管理
確認網站後才初始化 Git。平常在同一工作區開分支、修改、預覽、推送並合併；不複製專案管理版本。`.gitignore` 已排除建置結果與系統檔。

## GitHub Pages 審閱站
推送或合併到 `main` 後，GitHub Actions 自動建置發布。Pages 來源設為 GitHub Actions。審閱站不指定 `--origin`，保留 noindex；網址可公開分享。`--base-path` 由 Pages 環境提供，本機預覽不需要設定。
