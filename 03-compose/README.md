# 03 - Docker Compose

**Hedef:** Multi-container uygulama, servis tanımları, `.env` ve `secret` yönetimi, `depends_on` ve `healthcheck`.

## 1. Hazırlık

```bash
cd 03-compose
cp .env.example .env
cp secrets/db_password.txt.example secrets/db_password.txt
```

## 2. Tüm Yığını Ayağa Kaldır

```bash
docker compose up --build -d
docker compose ps
```

Her servisin `healthy` durumuna geçtiğini gözlemle.

## 3. Nginx Üzerinden Test Et

```bash
curl http://localhost:8080/health

curl -X POST http://localhost:8080/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://docs.docker.com/compose/", "custom_code": "compose"}'

curl http://localhost:8080/stats/compose
curl -i http://localhost:8080/r/compose
```

## 4. Temizlik

```bash
docker compose down        # Volume'lar korunur
# docker compose down -v   # Volume'ları da siler
```
