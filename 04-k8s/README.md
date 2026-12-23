# 04 - Kubernetes Fundamentals

**Hedef:** Control plane / node mimarisi, `Pod`, `ReplicaSet`, `Deployment`, `Service`, `namespace` ve günlük `kubectl` kullanımı.

## 1. İmajı Yerel Cluster'a Yükle

```bash
# Repo kök dizininde:
docker build -f 02-optimization/Dockerfile -t url-shortener:v2 .

# kind kullanıyorsan:
kind load docker-image url-shortener:v2

# minikube kullanıyorsan:
# minikube image load url-shortener:v2
```

## 2. Manifest'leri Uygula

```bash
kubectl apply -f 04-k8s/
kubectl get all -n shortener
```

## 3. Uygulamayı Test Et

```bash
kubectl port-forward -n shortener svc/shortener-api 8000:8000
```

Başka bir terminalde:

```bash
curl http://localhost:8000/
curl http://localhost:8000/health

curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://kubernetes.io/docs/home/", "custom_code": "k8sdocs"}'

curl http://localhost:8000/stats/k8sdocs
```

## 4. Self-Healing, Scale ve Describe Pratikleri

```bash
# Pod'ların ReplicaSet tarafından nasıl yönetildiğini gör
kubectl get pods,rs,deploy,svc -n shortener

# Bir API pod'unu bilerek sil ve yenisinin oluşmasını izle
kubectl delete pod -n shortener -l app=shortener-api --field-selector=status.phase=Running
kubectl get pods -n shortener -w

# Kopya sayısını 5'e çıkar, sonra 2'ye düşür
kubectl scale deployment shortener-api -n shortener --replicas=5
kubectl scale deployment shortener-api -n shortener --replicas=2

# Log ve detay inceleme
kubectl logs -n shortener -l app=shortener-api --tail=20
kubectl describe deployment shortener-api -n shortener
```

## 5. Temizlik

```bash
kubectl delete namespace shortener
```
