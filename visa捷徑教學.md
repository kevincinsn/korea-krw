# 一鍵抓官方匯率：iPhone 捷徑「換匯工具」（6 步，不用 token）

**做好之後：** 只要點主畫面的「換匯工具」圖示，手機就會用你自己的網路去 Visa（和 Mastercard）官網查今天的官方匯率，然後直接打開換匯網站並自動帶入。網頁上會顯示「Visa 官方公告（手機查詢 時間）」。

> 每一步都是「搜尋動作 → 加入 → 貼上網址」。找動作時，在捷徑編輯畫面下方的「搜尋動作」框打字。

打開「捷徑」App → 右上 **＋** → 最上方名稱改成 **換匯工具**，然後依序加入：

**① 取得 URL 內容**：URL 貼上

```
https://raw.githubusercontent.com/kevincinsn/korea-krw/rates/visa_url.txt
```

（這是今天的 Visa 查詢網址，系統每 5 分鐘自動更新日期，你不用管日期。）

**② 取得 URL 內容**：再加一個，**什麼都不用填**。它會自動接上一步的結果，也就是去 Visa 官網查詢。

**③ 取得 URL 內容**：再加一個，URL 貼上（Mastercard 官網；被拒絕也沒關係，會自動略過）

```
https://www.mastercard.com/marketingservices/public/mccom-services/currency-conversions/conversion-rates?exchange_date=0000-00-00&transaction_currency=KRW&cardholder_billing_currency=TWD&bank_fee=0&transaction_amount=10000
```

**④ 文字**：加入「文字」，在框裡放入兩個變數：
- 點框 → 鍵盤上方點 **選取變數** → 點第 ② 步的「URL 的內容」；
- 按一下換行；
- 再 **選取變數** → 點第 ③ 步的「URL 的內容」。

**⑤ URL 編碼**：加入「URL 編碼」，不用改（自動帶入「文字」、選「編碼」）。

**⑥ 打開 URL**：加入「打開 URL」，在網址欄貼上下面這段，然後在最後面插入變數 **URL 編碼後的文字**：

```
https://kevincinsn.github.io/korea-krw/#d=
```

按 **完成**，先點一次「換匯工具」試跑。iPhone 第一次會問能否連線到 githubusercontent.com、visa.com.tw、mastercard.com，都按 **一律允許**。網站打開後，下方會短暫出現「已帶入官方匯率：Visa、Mastercard」。

---

### 放到主畫面（一次就好）

長按「換匯工具」→ **分享** → **加入主畫面** →（可點左邊小圖示換成你喜歡的照片）→ **加入**。
以後都從這個圖示開系統，每次打開就是「先查官方匯率，再進系統」。

### 選做：每天自動更新

「捷徑」App → **自動化** → **＋** → **特定時間 10:00、每天** → **立即執行** → 選「換匯工具」。
（不設定也沒關係，每次從主畫面點開都會重新查。）

---

**常見狀況**

- **網站顯示「這次官網沒有回傳可用的匯率」：** 可能是那時沒網路，或官網暫時拒絕。稍後再點一次就好。網頁會沿用上次的官方數字，並寫明查詢時間；超過 36 小時會標「（舊資料）」。
- **Mastercard 常常沒有數字：** Mastercard 有時會拒絕手機查詢，這是對方的設定。Visa 不受影響。
- **這個捷徑沒有任何密碼或 token**，可以放心使用。
