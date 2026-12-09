# 韓元換算・刷卡比較・行程提款地圖

手機網頁工具：https://kevincinsn.github.io/korea-krw/

- `index.html`：整個網頁（單一檔案）
- `data/atm.json`：行程地點周邊 ATM／銀行／超商／換錢所（OpenStreetMap，ODbL）
- `scripts/fetch_rates.py`＋`.github/workflows/rates.yml`：每 10 分鐘抓 Visa、Mastercard、臺灣銀行、兆豐韓元匯率，存到 `rates` 分支的 `rates.json`
- 個人資料（密碼、記錄）只存在使用者自己的手機瀏覽器，不在這個 repo
