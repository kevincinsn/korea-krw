# 韓元換算・刷卡比較・行程提款地圖

手機網頁工具：https://kevincinsn.github.io/korea-krw/

- `index.html`：整個網頁（單一檔案）
- `sw.js`：離線備援，只在打開網頁沒訊號時用上次存的版本（匯率等資料不經過它）
- E-World 專區：`index.html` 裡的「🎢 E-World」分頁（大邱이월드 樂園設施、路線、餐廳、費用，資料來自官網）
- 行程找店：`index.html` 裡的「🔎 行程找店」分頁（整趟行程搜尋、店家地圖、營業時間、飯店周邊超市）。網頁只寫「第幾天」，實際日期由使用者填，只存在手機
- `data/atm.json`：行程地點周邊 ATM／銀行／超商／換錢所（OpenStreetMap，ODbL）
- `scripts/fetch_rates.py`＋`.github/workflows/rates.yml`：每 5 分鐘抓 Visa、Mastercard、臺灣銀行、兆豐韓元匯率，存到 `rates` 分支的 `rates.json`
- 個人資料（密碼、記錄）只存在使用者自己的手機瀏覽器，不在這個 repo
