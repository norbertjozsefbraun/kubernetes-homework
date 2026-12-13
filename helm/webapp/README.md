# R89TY7HW Helm chart

A chart a teljes alkalmazást telepíti: a Python backendet, az Nginx frontendet és a load generatort, a hozzájuk tartozó Service-ekkel, ConfigMapekkel és a HPA-val.

Használat a repository gyökeréből:

```bash
./deploy.sh                        # telepítés vagy frissítés
helm uninstall webapp -n r89ty7    # eltávolítás
```

Minden beállítás a `values.yaml` fájlban módosítható, a sablonokhoz nem kell hozzányúlni:

- `python`: image, replikák száma, erőforrások, Service port
- `hpa`: minimum és maximum replikaszám, CPU-cél
- `nginx`: image, replikák száma, NodePort, erőforrások
- `loadGenerator`: replikák száma, erőforrások, a terhelés beállításai

Módosítás után a `./deploy.sh` frissíti az alkalmazást, és újraindítja azokat a podokat, amelyeknek megváltozott a beállítása.

Az Nginx által kiszolgált oldal a `files/index.html`.
