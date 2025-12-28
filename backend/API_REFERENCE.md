# API 參考文件

## URL 風險分析

**端點 (Endpoint):** `POST /`

使用多種分析方法（包括 PhishTank、機器學習模型和 WHOIS 網域年齡）檢查 URL 是否存在潛在的網路釣魚或詐欺風險。

### 請求 (Request)

**Content-Type:** `application/json`

**Body:**

```json
{
  "url": "http://example.com"
}
```

| 欄位 | 類型 | 描述 |
|---|---|---|
| `url` | string | **必填**。要分析的 URL。 |

### 回應 (Response)

**狀態碼:** `200 OK`

**Content-Type:** `application/json`

**Body:**

回應是一個包含各種測試結果的 JSON 陣列。

```json
[
  {
    "phishtank": "safe" 
  },
  {
    "MLtest": "safe"
  },
  {
    "test_result": {
      "Country": "US",
      "Created": "1995-08-14",
      "Domain_age": 356.2
    },
    "is_fraud": false,
    "is_gov": false,
    "is_edu": false
  },
  {
    "ServerLocation": "US"
  }
]
```

**欄位描述:**

1.  **PhishTank 檢查**:
    *   `phishtank`: `"safe"` (安全) 或 `"unsafe"` (不安全)。檢查 URL 是否存在於 PhishTank 資料庫中。此資料庫目前每日更新，可以視需求調整更新頻率。

2.  **機器學習檢查**:
    *   `MLtest`: `"safe"` (安全) 或 `"unsafe"` (不安全)。使用機器學習模型根據 URL 特徵預測網路釣魚機率。

3.  **網域資訊 (WHOIS)**:
    *   `test_result`: 包含 WHOIS 詳細資訊的物件。
        *   `Country`: 網域註冊商的國家代碼。
        *   `Created`: 網域建立日期 (YYYY-MM-DD)。
        *   `Domain_age`: 網域年齡（以月為單位，近似值）。
    *   `is_fraud`: 布林值。如果網域被認為可疑（例如非常新），則為 `true`，否則為 `false`。
    *   `is_gov`: 布林值。如果符合政府白名單，則為 `true`。目前設計為一個json檔案可以視需求增加政府網站白名單。 /backend/gov_whitelist.json
    *   `is_edu`: 布林值。如果是 `.edu.tw` 網域，則為 `true`。

4.  **伺服器位置**:
    *   `ServerLocation`: 伺服器 IP 位址的國家代碼，如果失敗則為 `"fail to get an ip"`。

### 錯誤回應

**狀態碼:** `400 Bad Request`

```json
{
  "error": "Missing 'url' in request body"
}
```

#### 錯誤處理
- 若 WHOIS、Phishtank、ML API 訪問失敗後端會回傳對應的錯誤訊息到前端；前端則會預設顯示無法訪問的 API 結果為不安全
- 若 Redis 不可用，則會繼續訪問 WHOIS、Phishtank、ML 的 API 
