# 詐騙及風險網站檢測微服務

## 專案簡介 / Project Overview
本專案將原本難取得的網址相關資訊，以簡單易懂的方式公開，並提供判斷依據與詳細資料供民眾查閱。並分析常見詐騙模式並檢測網站流量與連線異常，標示主機所在地與轉向情況，協助民眾快速辨別網址是否可信，給出參考建議。

需請法務同仁確認第三方檢測服務NordVPN是否能夠授權API使用。

## 系統架構 / System Architecture
### 架構圖
```mermaid
---
title: System Architecture
---
flowchart RL
    whois_db[(whois db)]
    redis[(Cache Server)]
    front[Frontend]
    back[Backend Server]
    
    User <---> front
    front <----> back
    
    subgraph backend
        back <----> redis
        back <----> whois_db
        back <----> ML
        back <----> NordVPN
    end
```

### 使用到的主要技術堆疊（Tech Stack）


| 類別     | 使用技術/版本 | 備註 |
| -------- | ------------- | ---- |
| Frontend | Flutter       |      |
| Backend Server | Python Flask |   python >= 3.11, flask == 3.1.2   |
| Cache Server | Redis |   redis == 7.1.0   |
| Machine Learning | Random Forest 演算法 |      |

## 安裝與執行方式 / Installation & Run
### Backend service
```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
### Frontend page
請替換 page/anti_fraud/anti_fraud_view.dart 變數 _apiUrl 為後端 api 地址。

### Redis for Cache (Optional)
建議使用 Redis 作為網站檢測結果的快取伺服器，可以有效減少伺服器所需回應時間。

啟用 Redis：

```bash
# Recommended, run the official Redis Docker image.
docker run -d -p 127.0.0.1:6379:6379 redis:latest
# Download and run Redis local, check the reference link for way to download
# Bind 127.0.0.1 to limit the network access for localhost only.
echo "bind 127.0.0.1" > redis.conf
redis-server redis.conf &
```
> https://github.com/redis/redis#getting-started

## 功能說明 / Features


| 功能編號 | 功能名稱 | 簡述 | 資料來源描述 |
| -------- | -------- | --- | -------- |
| 1 | URL 風險檢測 | 透過機器學習模型、whois 資料庫和第三方檢測服務 NordVPN Link Checker 判斷 URL 的風險，並給出安全建議。 | 無使用政府資料 |


