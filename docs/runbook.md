# Runbook

## OrderAPIAvailabilitySLOBreach
1. `docker compose logs order-api` (ou `kubectl -n cfd-sim logs deploy/order-api`) : chercher `"level": "ERROR"`.
2. `curl localhost:8000/readyz` : si 503, la base est injoignable → vérifier Postgres.
3. Après un déploiement récent : `make k8s-rollback`.

## OrderAPILatencySLOBreach
1. Dashboard Grafana « CFD Sim » : la latence suit-elle le débit ?
2. Vérifier les ressources de Postgres et d'order-api (`kubectl top pods -n cfd-sim`).
3. Reproduire avec `make load-test` pour confirmer.

## PriceFeedDown
1. `curl localhost:8081/healthz` : le service répond-il ?
2. `docker compose logs pricing-feed`. order-api se reconnecte seul ; les ordres sont refusés tant qu'il n'a pas de prix.
3. pricing-feed doit rester à 1 réplica (chaque instance a sa propre marche aléatoire).
