# 讓團員名單在手機、電腦間同步：取得 GitHub token（5 步）

token 是一把「只能開 korea-krw 這個倉庫」的鑰匙。網頁會用它把團員名單和提款紀錄加密後存到 GitHub。
**每台手機或電腦只要做一次。**

1. **打開產生 token 的頁面**
   用手機 Safari 或電腦打開 <https://github.com/settings/personal-access-tokens/new>，如果要求登入，就登入你的 GitHub 帳號（kevincinsn）。

2. **填名稱、選到期日**
   - 「Token name」：隨便填，例如 `krw-sync`。
   - 「Expiration」：清單裡如果有 **No expiration** 就選它；沒有的話選 **Custom**，日期選最晚能選的那一天（通常是一年後）。

3. **只開放 korea-krw 這一個倉庫**
   - 「Repository access」：選 **Only select repositories**，再從清單選 **kevincinsn/korea-krw**。
   - 「Permissions」：點「Add permissions」（或展開 Repository permissions），找到 **Contents**，改成 **Read and write**。其他全部不用動（Metadata 會自動變成唯讀，這是正常的）。

4. **產生並複製**
   拉到最下面按 **Generate token**，畫面會出現一串 `github_pat_` 開頭的文字，按旁邊的複製圖示。
   ⚠️ 這串只會顯示這一次，不要傳給任何人、不要截圖分享。

5. **貼到網頁裡**
   打開 <https://kevincinsn.github.io/korea-krw/>，進入「⚙️ 維護專區」（掃臉或輸入密碼），往下找到「☁ GitHub 同步」，把 token 貼到欄位裡，按「儲存並同步」。
   看到「☁ 已同步 hh:mm」就完成了。

---

**常見狀況**

- 顯示「token 無效或已過期」：token 過期或貼錯了，重做第 1～5 步。
- 顯示「token 權限不足」或「找不到儲存庫」：第 3 步沒選 korea-krw，或 Contents 不是 Read and write。
- 換手機或清除了 Safari 資料：進維護專區時會要你輸入一次「主密碼」，再重貼一次 token 即可，資料會從 GitHub 拉回來。
- 不想再同步：在同一區按「移除這台裝置的 token」。另外到 <https://github.com/settings/personal-access-tokens> 把那把 token 刪掉，就完全失效了。
