# 01 - Docker Fundamentals

**Hedef:** Image, container, registry, volume, network ve container lifecycle kavramlarını pratikte görmek.

## 1. İmajı Derle (Repo kök dizininden)

```bash
docker build -f 01-fundamentals/Dockerfile -t url-shortener:v1 .
docker images url-shortener
```

## 2. Özel Network ve Named Volume Oluştur

```bash
docker network create shortener-net
docker volume create shortener-data
```

## 3. Container'ı Çalıştır ve Test Et

```bash
docker run -d \
  --name shortener-v1 \
  --network shortener-net \
  -p 8000:8000 \
  -v shortener-data:/data \
  url-shortener:v1

curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://kubernetes.io", "custom_code": "k8s"}'

curl http://localhost:8000/stats/k8s
```

## 4. Kalıcılık (Volume) ve Lifecycle Testi

Container'ı silip yeniden oluşturduğunda `/stats/k8s` hâlâ dönmeli:

```bash
docker stop shortener-v1
docker rm shortener-v1

docker run -d \
  --name shortener-v1 \
  --network shortener-net \
  -p 8000:8000 \
  -v shortener-data:/data \
  url-shortener:v1

curl http://localhost:8000/stats/k8s
```

## 5. İnceleme ve Registry (Opsiyonel)

```bash
docker logs -f shortener-v1
docker exec -it shortener-v1 ls -la /data
docker network inspect shortener-net

# Docker Hub'a göndermek için:
# docker tag url-shortener:v1 <kullanici-adin>/url-shortener:v1
# docker push <kullanici-adin>/url-shortener:v1
```
