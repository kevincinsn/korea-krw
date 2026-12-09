# iPhone 捷徑「換匯工具」：一點開就用手機查 Visa／Mastercard 官方匯率（設定一次，約 8 分鐘）

**原理：** Visa（以及部分時候的 Mastercard）會擋雲端伺服器，但不擋一般手機網路。
這個捷徑放在主畫面，你點它時會這樣做：

1. 用你手機自己的網路，去 Visa 官網讀一次今天的公告匯率；
2. 也試讀一次 Mastercard 官網（被拒絕就略過，不會卡住）；
3. 把讀到的官方數字交給 GitHub 存起來；
4. 自動打開換匯網站。網頁約 1 分鐘內會顯示「Visa 官方公告（手機查詢 時間）」。

另外，每天早上 10:00 也會自動跑一次，所以就算你當天沒點開，數字也會更新。

**需要：** iPhone 內建的「捷徑」App，以及照〈token教學.md〉做好的那把 `github_pat_…` token。
**用語：** 以 iOS 17／18 繁體中文介面為準。找動作時，在畫面下方「搜尋動作」框打字最快。插入變數的方式：點欄位後，鍵盤上方會出現變數列，點選即可。

---

## 第一部分：建立捷徑「換匯工具」

打開「捷徑」App → 右上角 **＋** → 最上面名稱改成 **換匯工具**。依序加入下面的動作。

### A. 讀 Visa

**1｜格式化日期**
- 加入「格式化日期」，日期選 **目前日期**。
- 展開（點右邊箭頭）：日期格式 **自訂**，格式字串輸入 `MM/dd/yyyy`；時間格式 **無**。

**2｜文字**
- 加入「文字」，貼上下面這一行，再把兩個 `〔日期〕` 換成變數 **格式化的日期**：

```
https://www.visa.com.tw/cmsapi/fx/rates?amount=1&fee=0&utcConvertedDate=〔日期〕&exchangedate=〔日期〕&fromCurr=TWD&toCurr=KRW
```

**3｜取得 URL 內容**
- 加入「取得 URL 內容」，URL 會自動帶入上一步的「文字」。點動作名稱改名為 **Visa回覆**。

**4｜取得字典值**
- 取得 **值**，鍵 `originalValues.fxRateVisa`，來源 **Visa回覆**。改名為 **Visa匯率**。

**5｜取得字典值**
- 取得 **值**，鍵 `originalValues.lastUpdatedVisaRate`，來源 **Visa回覆**。改名為 **Visa時間**。

### B. 試讀 Mastercard（被拒絕就略過）

**6｜取得 URL 內容**
- URL 貼上下面這一行（整行，不用改）：

```
https://www.mastercard.com/marketingservices/public/mccom-services/currency-conversions/conversion-rates?exchange_date=0000-00-00&transaction_currency=KRW&cardholder_billing_currency=TWD&bank_fee=0&transaction_amount=10000
```

- 改名為 **MC回覆**。

**7｜如果**
- 加入「如果」：輸入 **MC回覆**，條件 **包含**，文字填 `conversionRate`。
- 在「如果」和「否則」之間，加入 **取得字典值**：取得 **值**，鍵 `data.conversionRate`，來源 **MC回覆**。
- 「否則」裡面不用放東西。
- 在「結束如果」之後，加入 **設定變數**：變數名稱 `MC匯率`，輸入選 **如果結果**。

**8｜取得字典值（Mastercard 日期，選做）**
- 可略過。若要顯示日期：同樣放在「如果」裡，鍵 `data.fxDate`，再用「設定變數」存成 `MC日期`。

### C. 交給 GitHub 存起來

**9｜取得 URL 內容**
- URL：

```
https://api.github.com/repos/kevincinsn/korea-krw/dispatches
```

- 展開：
  - 方法：**POST**
  - 標頭（加 2 個）：
    - `Authorization` ＝ `Bearer 你的token`（Bearer 後空一格，再貼上 `github_pat_…`）
    - `Accept` ＝ `application/vnd.github+json`
  - 要求本文：**JSON**，加入欄位：
    - 文字 `event_type` ＝ `visa`
    - 字典 `client_payload`，裡面加文字欄位：
      - `rate` ＝ 變數 **Visa匯率**
      - `updated` ＝ 變數 **Visa時間**
      - `date` ＝ 變數 **格式化的日期**
      - `mc_rate` ＝ 變數 **MC匯率**
      - `mc_date` ＝ 變數 **MC日期**（第 8 步略過的話，這欄也省略）

### D. 打開換匯網站

**10｜打開 URL**
- 加入「打開 URL」，貼上 `https://kevincinsn.github.io/korea-krw/`

按「完成」。**先試跑一次：** 點捷徑執行。第一次 iPhone 會問能否連線到 visa.com.tw、mastercard.com、api.github.com，都按 **一律允許**。

---

## 第二部分：放到主畫面並換圖示

1. 在「捷徑」App 長按 **換匯工具** → **分享** → **加入主畫面**。
2. 名稱維持「換匯工具」。點左邊的小圖示 → **選擇照片**（或「拍照／選擇檔案」），可換成任何你喜歡的圖片（例如韓元或國旗圖）。
3. 按 **加入**。之後在主畫面點「換匯工具」，就會先查官方匯率，再打開網站。

> 小提醒：從主畫面打開時，最上方會短暫出現捷徑執行的橫幅，這是正常的。

---

## 第三部分：每天自動執行一次

1. 「捷徑」App 下方 **自動化** → 右上 **＋**。
2. **特定時間** → 時間 **10:00**、重複 **每天** → 下一步。
3. 選 **立即執行**（舊版 iOS：關掉「執行前先詢問」），並關掉「執行時通知」。
4. 選捷徑 **換匯工具** → 完成。
   （自動執行時，最後一步會打開網站。如果不想早上自動跳出網站，可以另外複製一份捷徑，刪掉第 10 步「打開 URL」，自動化改選那一份。）

> 為什麼是 10:00 而不是 08:30：Visa 的日期以世界標準時間（UTC）為準。韓國早上 9 點前、台灣早上 8 點前，UTC 還是前一天，用「今天」的日期去查會被 Visa 拒絕。10:00 在台灣、韓國都安全。白天你手動點主畫面的「換匯工具」時，就不受這個限制。

---

## 常見狀況

- **網站上 Visa 或 Mastercard 顯示「（舊資料）」：** 超過 36 小時沒有新資料，點一次主畫面的「換匯工具」即可。
- **執行時出現 401／403（GitHub）：** token 貼錯或已過期。重做〈token教學.md〉，再把第 9 步的 `Authorization` 換成新 token。
- **Visa 出現 400：** 第 1 步格式要是 `MM/dd/yyyy`；或時間太早（見上方說明）。
- **Mastercard 沒有數字：** Mastercard 拒絕了這次查詢（403），捷徑會自動略過，網頁沿用上次的官方數字或維持手動欄位。
- **不要把這個捷徑分享給別人：** 裡面有你的 token。
