# 02 - Dockerfile & Image Optimization

**Hedef:** Layer mantığı, build cache, multi-stage build, `.dockerignore`, küçük imaj ve temel güvenlik pratiklerini öğrenmek.

## 1. İmaj Boyutlarını Karşılaştır

```bash
docker build -f 01-fundamentals/Dockerfile -t url-shortener:v1 .
docker build -f 02-optimization/Dockerfile -t url-shortener:v2 .
docker images url-shortener
```

`v1` (`python:3.12` tabanlı) yaklaşık 1 GB civarındayken `v2` (`slim` + multi-stage) çok daha küçük olmalıdır.

## 2. Layer Geçmişini İncele

```bash
docker history url-shortener:v1
docker history url-shortener:v2
```

## 3. Build Cache Testi

`app/main.py` içinde küçük bir değişiklik yapıp tekrar build al:

```bash
docker build -f 02-optimization/Dockerfile -t url-shortener:v2 .
```

`pip wheel` adımının `CACHED` olarak atlandığını gözlemle.

## 4. Non-root Kullanıcı ve Güvenlik Taraması

```bash
docker run --rm url-shortener:v2 id
# uid=...(appuser) döndürmeli, root (0) olmamalı.

# Yüklüyse güvenlik taraması:
docker scout cves url-shortener:v2
# veya
trivy image url-shortener:v2
```
