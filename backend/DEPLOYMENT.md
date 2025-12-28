# 部署指南 (Deployment Guide)

本指南提供部署 URL 風險分析後端服務的說明。

## 環境變數 (Environment Variables)

應用程式使用以下環境變數進行設定。請確保在您的生產環境中設定這些變數。

| 變數名稱 | 描述 | 預設值 |
|---|---|---|
| `PORT` | Flask 應用程式監聽的連接埠。 | `8001` |
| `REDIS_HOST` | Redis 伺服器的主機名稱或 IP 位址。 | `localhost` |
| `REDIS_PORT` | Redis 伺服器的連接埠。 | `6379` |

## Docker 部署

提供了 `Dockerfile` 以將應用程式容器化。

### 1. 建置 Docker 映像檔

```bash
cd backend
docker build -t townpass-backend .
```

### 2. 執行容器

您可以獨立執行容器，但它需要一個 Redis 實例。

**使用 Docker Network（推薦用於本地測試與 Redis）：**

```bash
# 建立網路
docker network create townpass-net

# 執行 Redis
docker run -d --name redis-server --network townpass-net redis

# 執行後端
docker run -d \
  --name townpass-backend \
  --network townpass-net \
  -p 8001:8001 \
  -e REDIS_HOST=redis-server \
  townpass-backend
```

**獨立執行（如果 Redis 是外部的）：**

```bash
docker run -d \
  -p 8001:8001 \
  -e REDIS_HOST=your.redis.host \
  -e REDIS_PORT=6379 \
  townpass-backend
```

## 生產環境設定

對於生產環境，建議在反向代理（如 Nginx）後方使用 **Gunicorn** 等 WSGI 伺服器。

### Gunicorn

`Dockerfile` 已經配置為使用 Gunicorn。

若要手動使用 Gunicorn 執行：

```bash
pip install gunicorn
gunicorn --bind 0.0.0.0:8001 app:app
```

### Redis

`執行容器` 章節已經透過 Redis 官方映像檔建立對應容器。如果需要使用非 Docker 的 Redis，請參考 [Redis 官方文件](https://github.com/redis/redis?tab=readme-ov-file#getting-started) 進行安裝與設定。

安裝後之參考啟動指令：

```bash
redis-server &
```

或著建立獨立的 Redis Docker 容器：

```bash
docker run -d --name redis-server -p 6379:6379 redis
```

### 建議架構

1.  **反向代理 (Nginx/Traefik)**：處理 SSL 終止並將請求轉發到後端容器。
2.  **應用程式容器**：透過 Gunicorn 執行 Flask 應用程式。
3.  **Redis 容器/服務**：用於快取的託管 Redis 實例。

### Docker Compose 範例

在根目錄或 backend 目錄中建立 `docker-compose.yml` 檔案：

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8001:8001"
    environment:
      - REDIS_HOST=redis
      - REDIS_PORT=6379
    depends_on:
      - redis
    restart: always

  redis:
    image: redis:7-alpine
    restart: always
```

執行方式：
```bash
docker-compose up -d
```
