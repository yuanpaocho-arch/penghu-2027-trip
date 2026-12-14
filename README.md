# 2027 寒假澎湖慢旅（4–6 人團｜3D2N & 4D3N）｜線上同步投票＆部署指南

這是一個由**單一權威真值表**（`preplan-draft/00-budget-canonical.json`）自動建置的**純靜態、免註冊、跨手機即時同步**澎湖旅遊企劃與投票網站：

- **線上共用網址**：https://yuanpaocho-arch.github.io/penghu-2027-trip/
- **預選成員直連（支援最多 6 人 `v1`–`v6`）**：
  - 成員 1：`https://yuanpaocho-arch.github.io/penghu-2027-trip/?as=v1`
  - 成員 2：`https://yuanpaocho-arch.github.io/penghu-2027-trip/?as=v2`
  - （依此類推至 `?as=v6`）

---

## 一、日常使用方式（單一網址雲端自動同步）

1. **全員打開同一個線上網址**（建議用 iPhone Safari 或桌機瀏覽器，亦可「分享 → 加入主畫面」）。
2. 網頁預設自動連上共用同步房間 **`penghu2027`**（每 10 秒及切回分頁自動同步，互不覆蓋）。
3. 切換你的成員身分（`v1`–`v6` 可自訂暱稱），完成 7 題投票（含飲食忌口），並可隨時於上方試算器切換 **4 / 5 / 6 人 × 3 天 2 夜 / 4 天 3 夜 × 出發機場（CYI / RMQ / KHH）× 租車配置 × 旅宿**。
4. 切換四大候選梯次時，下方的 **奎壁山摩西分海官方乾潮時段** 與 **週一～週日餐廳／室內館公休警示** 會即時自動對齊。

---

## 二、單一資料源重建與一鍵發布同步

```powershell
# 1. 由 00-budget-canonical.json 重新生成 index.html、.ics、og-cover.jpg、apple-touch-icon.png
python .\scripts\build_site.py

# 2. 本地驗證（Node 語法與同步檢查，不寫入 Git 與 Drive）
python .\scripts\publish.py --summary "本地驗證" --dry-run --skip-git --skip-pages --skip-drive

# 3. 正式一鍵驗證、推播 GitHub Pages 並同步 Google Drive（帳號：yuanpaocho@gmail.com）
python .\scripts\publish.py --summary "發布澎湖 2027 互動投票網"
```
