# Docker & Kubernetes Öğrenme Yolculuğu

Tek bir **URL Kısaltıcı (FastAPI)** uygulamasını sıfırdan alarak dört adımda container dünyasından Kubernetes orkestrasyonuna taşıyan uygulamalı öğrenme deposu.

## Klasör Yapısı

```text
docker-k8s-journey/
├── app/                 # Ortak uygulama kodu (dosya veya Postgres + Redis modu)
├── 01-fundamentals/     # Tek container, volume, bridge network, lifecycle, registry
├── 02-optimization/     # Layer mantığı, build cache, multi-stage, .dockerignore, security
├── 03-compose/          # Multi-container, env/secret, depends_on, healthcheck, Nginx
└── 04-k8s/              # Namespace, ConfigMap/Secret, Deployment, ReplicaSet, Service
```

## Nasıl İlerlemelisin?

1. **`01-fundamentals`**: `app/main.py` uygulamasını `STORAGE_BACKEND=file` modunda çalıştırıp container yaşam döngüsünü, volume kalıcılığını ve özel ağları deneyimle.
2. **`02-optimization`**: Aynı uygulamanın imajını multi-stage build, `.dockerignore`, doğru layer sırası ve non-root kullanıcı ile küçült ve güvenlik taramasından geçir.
3. **`03-compose`**: Uygulamayı PostgreSQL, Redis ve Nginx ile birlikte tek bir `docker compose up` komutuyla ayağa kaldır; `.env`, secret ve `healthcheck` akışını test et.
4. **`04-k8s`**: Aynı stack'i yerel Kubernetes (`kind` veya `minikube`) üzerine taşı; self-healing, ölçekleme (`scale`) ve sürüm güncelleme (`rollout`) komutlarını uygula.

## Gereksinimler

- Docker Engine / Docker Desktop
- `kubectl`
- Yerel Kubernetes için `kind` veya `minikube` (ya da Docker Desktop Kubernetes)
- (Opsiyonel) İmaj güvenlik taraması için `trivy` veya `docker scout`
