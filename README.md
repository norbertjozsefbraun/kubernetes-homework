# Kubernetes homework - R89TY7

Minden az `r89ty7` namespace-ben fut. RandomPort-1 = 8080, RandomPort-2 = 31351.

## 1. Application overview

Az alkalmazás egy Nginx frontendből és egy Flask backendből áll. Az Nginx kiszolgálja a HTML oldalt, az `/api/` és a `/health` kéréseket pedig továbbítja a backendnek. Egy külön load generator terheli a backendet, hogy a HPA skálázása látható legyen. A load generator ugyanazt az image-et használja, mint a backend, csak más `APP_MODE` értékkel.

## 2. Architecture

```
Böngésző
   |  NodePort 31351
   v
nginx-frontend (1 pod)
   |  http://python-backend:8080
   v
python-backend Service (ClusterIP)  <---  python-load-generator (1 pod)
   |  5000
   v
python-backend (2-5 pod)  <---  python-hpa
```

Az Nginx és a load generator beállításai ConfigMapben vannak (`nginx-config`, `load-generator-config`).

## 3. Docker image creation

```bash
docker build -t bnorbi724/python-homework:2.0 python-app
docker push bnorbi724/python-homework:2.0
```

Az `1.0` image ugyanígy készült, az `app.py` korábbi változatából (`5b2241e` commit).

## 4. Kubernetes deployment

```bash
kubectl create namespace r89ty7
cd k8s-scripts
kubectl apply -f python-deployment.yaml -f python-service.yaml -f python-hpa.yaml
kubectl apply -f nginx-configmap.yaml -f nginx-deployment.yaml -f nginx-service.yaml
kubectl apply -f load-generator-configmap.yaml -f load-generator-deployment.yaml
```

A frontend címe: `http://<NODE-IP>:31351`

A 8. feladatban átírtam néhány fájlt, ezért ezekben már a 2.0 image és a megnövelt terhelés szerepel. A kezdeti értékek (1.0 image, 1 / 5 / 3 terhelés) a `9d23710` commitban és a Helm chartban láthatók.

## 5. Load generation

A load generator a ConfigMapből, környezeti változókon keresztül kapja a beállításait:

- `BACKEND_URL`: a backend Service címe
- `REQUEST_INTERVAL`: várakozás két kéréscsomag között, másodpercben
- `COMPUTE_DURATION`: egy számítás hossza, másodpercben
- `CONCURRENT_REQUESTS`: egyszerre küldött kérések száma

Módosítás után újra kell indítani, mert a változókat csak induláskor olvassa be:
`kubectl rollout restart deployment/python-load-generator -n r89ty7`

Három terhelést próbáltam ki, még HPA nélkül:

| Terhelés | Interval / duration / concurrent | A két backend pod CPU-használata |
|---|---|---|
| [alacsony](pictures/cpucons-during-loadg-low.png) | 10 / 1 / 1 | 33m, 28m |
| [közepes](pictures/cpucons-during-loadg-medium.png) | 8 / 2 / 1 | 63m, 80m |
| [magas](pictures/cpucons-during-loadg-high.png) | 1 / 10 / 10 | 456m, 440m |

A [kezdeti beállítással](pictures/cpucons-during-loadg-standard.png) (1 / 5 / 3) 337m és 409m volt.

## 6. Resource management

| | CPU request / limit | Memória request / limit |
|---|---|---|
| python-backend | 100m / 500m | 128Mi / 256Mi |
| nginx-frontend | 50m / 250m | 64Mi / 128Mi |
| python-load-generator | 50m / 200m | 64Mi / 128Mi |

### Kérdések (task.pdf, 5. fejezet: Resource monitoring and limits)

**1. What is the difference between CPU requests and CPU limits?**

A request a konténernek garantált CPU, ez alapján ütemez a scheduler. A limit a felső korlát, amit nem léphet túl.

**2. What happens when a container tries to consume more CPU than its limit?**

A kernel visszafogja (throttling), de nem állítja le, csak lassabban fut.

**3. What happens when a container exceeds its memory limit?**

A kernel leállítja (`OOMKilled`), majd a kubelet újraindítja.

**4. Why are CPU requests important for HPA?**

A HPA a kihasználtságot a request százalékában számolja, request nélkül nem tud skálázni.

**5. Which component should consume most of the CPU during the high-load experiment?**

A python-backend podok, mert ők számolják a prímeket. A load generator csak a válaszokra vár.

## 7. HPA

A `python-hpa` 2 és 5 replika között skálázza a backendet, a cél 50% átlagos CPU-kihasználtság.

### Kérdés (task.pdf, 6. fejezet: Horizontal Pod Autoscaling)

**Explain the relationship between CPU requests, CPU utilization, and HPA scaling.**

A kihasználtság a CPU-használat és a request (100m) hányadosa. Ha ez 50% felett van, a HPA növeli a replikák számát, ha alatta, csökkenti:

`kívánt replikák = ceil(aktuális replikák * kihasználtság / 50%)`

### A skálázás eredménye

Alacsony terhelésnél 2 replika futott. Magas terhelésnél a HPA 5-re skálázott, és ott meg is állt, pedig a kihasználtság 400% felett volt:

![](pictures/hpa-scale-up.png)

A terhelés csökkentése után visszaállt 2 replikára. Ez nem azonnal történik, mert a HPA alapból 5 percet vár a leskálázással:

![](pictures/hpa-scale-down.png)

## 8. Fault tolerance

**Python pod törlése.** A `9qqk8` végű pod helyett azonnal létrejött a `82z7k` végű, ami 6 másodperc múlva készen állt. Az alkalmazás az Nginxen keresztül továbbra is elérhető volt, mert a másik pod közben futott.

![](pictures/pod-deleted-replaced.png)
![](pictures/deleting-pod-watch-pods.png)

**Nginx pod törlése.** Az `xjg5z` végű pod helyett létrejött a `wc5l9` végű, ami 4 másodperc múlva készen állt.

![](pictures/nginx-pod-deleted-command.png)
![](pictures/nginx-pod-deleted-replaced.png)

Egy második törlés közben másodpercenként hívtam a frontendet. Mivel csak egy Nginx pod van, pár másodpercig nem válaszolt, aztán magától helyreállt:

![](pictures/stopped-working-frontend-while-deletion-when-nginx-was-deleted.png)

A 7.3 feladat öt kérdése és a válaszok a [README.txt](README.txt) fájlban vannak, ahogy a feladat kéri.

## 9. Helm

```bash
./deploy.sh                        # telepítés, vagy frissítés a values.yaml módosítása után
helm status webapp -n r89ty7
helm uninstall webapp -n r89ty7    # eltávolítás
```

### Kérdés (task.pdf, 9.5 F: Uninstall the application)

**Explain which resources are removed and what happens to the namespace.**

A `helm uninstall` a chart összes erőforrását törli (Deploymentek, Service-ek, ConfigMapek, HPA). A namespace megmarad, mert az nem része a chartnak, hanem a `--create-namespace` hozza létre.

## 10. Test results

A skálázás és a podok törlésének eredményei a 7. és a 8. fejezetben vannak.

**A frontend és az API az Nginxen keresztül** (az `/api/health` azért 404, mert a helyes útvonal a `/health`):

![](pictures/nginx-frontend-working.png)

**A backend elérése a Service nevén, a klaszteren belülről:**

![](pictures/python-backend-communication-working.png)

**Két különböző backend hostname:**

![](pictures/hostnames.png)

**CPU-fogyasztás magas terhelésnél:**

![](pictures/cpucons-during-loadg-high.png)

**8.1 - Az Nginx oldal módosítása a ConfigMapben:**

![](pictures/nginx-configmap-updated-and-served.png)

**8.2 - Rolling update 1.0-ról 2.0-ra.** A régi podok csak akkor álltak le, amikor az újak már készen voltak:

![](pictures/new-versioned-pods-deploying-old-ones-terminated.png)
![](pictures/slowly-changing-to-new-version.png)
![](pictures/rolled-out-new-version.png)

**8.3 - A load generator új beállítása (1 / 8 / 6).** A CPU-kihasználtság 361%, a HPA 5 replikát futtat:

![](pictures/updated-configmap-works-for-load-generator.png)

**A Helm chart ellenőrzése és telepítése:**

![](pictures/helm-checks.png)
![](pictures/helm-installs-webapp.png)

**Helm frissítés.** A `requestInterval` értékét 1-ről 2-re módosítottam, és a load generator már ezt használja:

![](pictures/helm-upgrades.png)
![](pictures/request-interval-is-2.png)

**Eltávolítás, majd újratelepítés:**

![](pictures/uninstall-then-works-again.png)
