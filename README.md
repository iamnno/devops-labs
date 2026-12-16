# devops-labs

DevOps labs, KPI.

- `app-web` - static site (nginx), lab 1
- `infra` - Terraform, lab 2
- `efk` - Elasticsearch + Fluentd + Kibana, lab 3
- `monitoring` - Prometheus + Grafana, lab 4
- `pyapp` - FastAPI app for labs 3 and 4

## Lab 1

GitHub Actions builds the image from `app-web` and pushes it to Docker Hub on every push to `main`.
On the VM:

```
docker run -d --name web --restart unless-stopped -p 80:80 <user>/devops-lab1:latest
docker run -d --name watchtower --restart unless-stopped -v /var/run/docker.sock:/var/run/docker.sock nickfedor/watchtower --interval 30 --cleanup web
```

## Lab 2

```
cd infra
terraform init
terraform plan
terraform apply
terraform destroy
```

## Lab 3

```
cd efk
docker compose up -d --build
cd ../pyapp
pip install -r requirements.txt
uvicorn app:app --port 8000
python load.py 200
```

Kibana: http://localhost:5601, data view `app-*`.

## Lab 4

```
cd monitoring
docker compose up -d
```

Metrics: http://localhost:9091/metrics, Prometheus: http://localhost:9090, Grafana: http://localhost:3000.
