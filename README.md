# Survive or Die — ML mini-games on Kubernetes

A full-stack, cloud-native application: five machine-learning mini-games (Kaggle datasets) served by a Python ML service, a Java Spring Boot backend with Google login, and a Vue.js frontend — deployed on a **self-built kubeadm Kubernetes cluster** and on **Azure Kubernetes Service (AKS)** provisioned with **Terraform**, with a **Jenkins CI/CD** pipeline.

**Live demo (AKS):** https://minigames-ilias.italynorth.cloudapp.azure.com — may be offline outside demo periods to save cloud costs.

**Keywords:** Kubernetes (K8s), kubeadm, Azure, AKS, Terraform, Infrastructure as Code, Docker, Podman, Buildah, Helm, Kustomize, Jenkins, CI/CD, Gateway API, Envoy Gateway, cert-manager, Let's Encrypt, TLS, Calico, NetworkPolicy, RBAC, HPA, etcd backup/restore, containerd, KVM, libvirt, cloud-init, RHEL, Linux, GitHub Container Registry (GHCR), Java 25, Spring Boot 4, Spring Security, OAuth2, OpenID Connect, PostgreSQL, Flyway, Python, FastAPI, scikit-learn, Vue 3, TypeScript, nginx, Docker Compose.

---

## Architecture

```mermaid
flowchart LR
    U[Browser] -->|HTTPS| GW["Gateway API (Envoy Gateway)<br/>TLS: cert-manager + Let's Encrypt"]
    GW -->|"/"| FE["frontend<br/>Vue 3 + nginx"]
    GW -->|"/api /oauth2 /login /logout"| BE["backend<br/>Java 25 · Spring Boot 4"]
    BE -->|predictions| ML["survive-ml<br/>Python · FastAPI · scikit-learn"]
    BE -->|users, results, sessions| DB[("PostgreSQL 17")]
    BE -->|OpenID Connect| G[Google]
```

| Component | Technology | Role | Exposure |
|---|---|---|---|
| **frontend** | Vue 3, TypeScript, Vite, nginx (UBI) | single-page app; game forms are generated from each game's schema | public (via Gateway) |
| **backend** | Java 25, Spring Boot 4, Spring Security, Spring Session JDBC, Flyway | Google login, sessions, game proxy, result storage, roles | public paths only (via Gateway) |
| **survive-ml** | Python 3.12, FastAPI, scikit-learn | serves 5 trained models; owns the game catalog and input validation | internal only |
| **postgres** | PostgreSQL 17 (StatefulSet + PersistentVolume) | users, results, HTTP sessions | internal only |

### Request flow
- **Play:** browser → backend → survive-ml → backend. If the user is logged in, the backend stores the result in PostgreSQL in the same request; the browser never submits results itself.
- **History:** `GET /api/me/results` returns only the caller's results — the user is always taken from the session, never from the URL.

---

## The games

| Game | Dataset | Model task | Accuracy |
|---|---|---|---|
| Titanic | Kaggle *Titanic* | binary | ~80% |
| Spaceship Titanic | Kaggle *Spaceship Titanic* | binary | ~81% |
| Forage or Perish | Kaggle *Mushroom Classification* (UCI) | binary | ~100% |
| Valar Morghulis | Kaggle *Game of Thrones* character data | binary | ~78% |
| The Sorting Hat | synthetic (generated) | 4-class | ~79% |

Each model is a scikit-learn `Pipeline` (imputation, one-hot encoding, `HistGradientBoostingClassifier`). Training writes the model plus a `schema.json` that defines the game's input fields; the API validates against it and the frontend renders its forms from it, so adding a game requires no Java or Vue changes. The survive-ml image trains during the build and fails the build below a minimum accuracy.

---

## Security

- **Authentication:** OAuth2 / OpenID Connect login with Google via Spring Security; no passwords are stored.
- **Sessions:** server-side, stored in PostgreSQL (Spring Session JDBC), so any backend replica can serve any request; `HttpOnly` session cookie.
- **CSRF protection:** Spring Security SPA mode (`XSRF-TOKEN` cookie + `X-XSRF-TOKEN` header).
- **Data isolation:** every user-data query is scoped to the authenticated user.
- **Authorization:** `USER` / `ADMIN` roles, checked against the database on each admin request; admin user management and self-service account deletion (results and sessions removed).
- **Kubernetes NetworkPolicies:** default-deny ingress; explicit allow rules (frontend → backend → survive-ml / PostgreSQL).
- **Kubernetes RBAC:** least-privilege `deployer` ServiceAccount for CI/CD — may patch Deployments in one namespace, cannot create pods or read Secrets.
- **Container images:** Red Hat UBI base images, non-root users, multi-stage builds, `runAsNonRoot` and no privilege escalation in pod specs.
- **Secrets:** never committed; injected as Kubernetes Secrets.

---

## Infrastructure

### Local Kubernetes cluster (kubeadm, built from scratch)
- **Virtualization:** KVM / QEMU / libvirt on RHEL; three Ubuntu 24.04 VMs created from cloud images with **cloud-init** (`infra/local-vms/`).
- **Cluster:** 1 control-plane node + 2 worker nodes, bootstrapped with **kubeadm**; **containerd 2** runtime; **Calico** CNI with NetworkPolicy enforcement.
- **Lifecycle operations:** cluster **upgrade from Kubernetes v1.35 to v1.36** with kubeadm (control plane, then workers with drain/uncordon); **etcd snapshot backup and restore**.
- **Add-ons:** local-path storage provisioner, **Envoy Gateway** (Gateway API), **metrics-server**, Jenkins — installed with **Helm**.

### Azure (AKS) — provisioned with Terraform
- **Terraform** (`infra/azure/`): resource group + AKS cluster (free control-plane tier, 2 nodes), Azure CNI Overlay networking with Calico network policy.
- **Ingress:** Envoy Gateway with a public Azure Load Balancer IP and an Azure DNS label.
- **TLS:** **cert-manager** with a Let's Encrypt `ClusterIssuer` (ACME HTTP-01), HTTP→HTTPS redirect.
- **Storage:** PostgreSQL on an Azure Managed Disk via the cluster's default StorageClass.

### Kubernetes manifests (Kustomize)
- `deploy/base/` — shared for all environments: Deployments, StatefulSet, Services, ConfigMap, HorizontalPodAutoscaler, NetworkPolicies, Gateway, HTTPRoute.
- `deploy/overlays/local/` — image tags and settings for the kubeadm cluster.
- `deploy/overlays/aks/` — HTTPS listener, hostname, ClusterIssuer, path-based routing, extra NetworkPolicies for AKS.
- Probes (startup / liveness / readiness), resource requests and limits, **HPA** on the backend (CPU-based, 2–5 replicas), rolling updates.

---

## CI/CD (Jenkins)

```mermaid
flowchart LR
    C[git push] --> J["Jenkins (in-cluster)<br/>SCM polling"]
    J --> A["Kubernetes agent pod<br/>Buildah"]
    A -->|build + push| R[(GHCR)]
    A -->|kubectl set image + rollout status| K[Kubernetes cluster]
    R -->|pull| K
```

- Jenkins controller runs **inside Kubernetes** (Helm chart, persistent volume).
- Each build runs in a **temporary agent pod** (Kubernetes plugin) using **Buildah** — no Docker daemon.
- Pipeline (`Jenkinsfile`): build the backend and frontend images → tag with the git commit hash → push to **GitHub Container Registry** → `kubectl set image` → `kubectl rollout status` (the build fails if the rollout does not become healthy).
- Deployment uses the least-privilege `deployer` ServiceAccount; no cluster credentials are stored in Jenkins.

---

## Repository layout

```
.
├── survive-ml/            Python ML service: training, FastAPI app, tests, Containerfile
├── backend/               Spring Boot backend, Flyway migrations, Containerfile
├── frontend/              Vue 3 SPA, nginx config, Containerfile
├── deploy/
│   ├── base/              Kubernetes manifests shared by all environments
│   ├── overlays/local/    kubeadm cluster
│   ├── overlays/aks/      Azure Kubernetes Service
│   └── rbac/              CI/CD ServiceAccount, Role, RoleBinding
├── infra/
│   ├── local-vms/         libvirt + cloud-init VM provisioning, node preparation script
│   └── azure/             Terraform for AKS
├── scripts/               helper scripts (database access, etc.)
├── compose.yaml           run the whole stack locally with Podman / Docker Compose
└── Jenkinsfile            CI/CD pipeline
```

---

## Running it

### Locally with Compose
Requires Podman (or Docker) and a Google OAuth client.

```bash
# survive-ml: download Kaggle data (Kaggle API token required), then build
cd survive-ml && ./scripts/download_data.sh && cd ..
podman build -t survive-ml:dev survive-ml/
podman build -t mini-games-backend:dev backend/
podman build -t mini-games-frontend:dev frontend/

# backend/.env (not committed)
#   GOOGLE_CLIENT_ID=...
#   GOOGLE_CLIENT_SECRET=...

podman compose up -d        # http://localhost:8080
```

### On Kubernetes
```bash
kubectl create namespace minigames
kubectl -n minigames create secret generic postgres-credentials \
  --from-literal=username=minigames --from-literal=password="$(openssl rand -base64 24)"
kubectl -n minigames create secret generic google-oauth --from-env-file=backend/.env

kubectl apply -k deploy/overlays/local     # or deploy/overlays/aks
```
Prerequisites: a default StorageClass, Envoy Gateway, metrics-server (for the HPA); on AKS additionally cert-manager.

### Azure infrastructure
```bash
cd infra/azure
export ARM_SUBSCRIPTION_ID=$(az account show --query id -o tsv)
terraform init
terraform plan -out=tfplan && terraform apply tfplan
az aks get-credentials --resource-group rg-minigames --name aks-minigames
# ...
terraform destroy           # remove everything when done
```

---

## Design decisions

- **Server-side sessions instead of JWT** — one browser client and one backend: sessions allow immediate logout/revocation, keep tokens out of browser storage, and reuse the existing PostgreSQL.
- **Python owns the game schema** — validation lives in the only service that knows each game's rules; Java forwards errors unchanged and the frontend is generated from the schema.
- **Server-trusted results** — results are stored from the prediction the backend received, never from client input.
- **Single origin** — frontend and API share one hostname, so cookies and CSRF work without CORS.
- **Images tagged with the git commit hash** — every deployed image maps to an exact commit.
- **Kustomize base + overlays** — identical application manifests on the kubeadm cluster and on AKS; overlays contain only environment differences.
- **Least-privilege CI/CD** — the pipeline can change image versions and nothing else.

## Possible next steps
- GitOps with Argo CD (Jenkins builds and commits tags; Argo CD deploys)
- Prometheus and Grafana monitoring (kube-prometheus-stack)
- Integration tests with Testcontainers in the pipeline
- survive-ml image build in CI with a Kaggle API secret