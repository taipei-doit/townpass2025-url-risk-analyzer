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
    front <----> redis
    front <----> back
    
    subgraph backend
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
| ML | RandomForest 演算法 |      |

<!-- 你好強大，hackmd大師 -->
<!-- 欸欸欸欸
 我們的架構長怎樣啊-->
<!-- 好問題  -->
<!-- frontend 吃 backend 回傳資料，backend 會 request 檢測網站、把結果cache到redis還有跑 ML -->
<!-- 好難我不會 -->

## 安裝與執行方式 / Installation & Run
### Backend service
```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
### Frontend page
請替換 page/anti_fraud/anti_fraud_view.dart 變數 _apiUrl 為後端 api 地址
### Redis for Cache (Optional)
建議使用 Redis 作為網站檢測結果的快取伺服器，可以有效減少伺服器所需回應時間。

```bash
$ redis-server
# make sure redis server is not exposed (TODO)
$ docker run -d -p 6379:6379 redis:latest
```
> https://github.com/redis/redis#getting-started

## 功能說明 / Features


| 功能編號 | 功能名稱 | 簡述 | 資料來源描述 (若為政府資料) |
| -------- | -------- | --- | -------- |
| 4.1 |     |     |      |


