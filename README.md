# dev-env

A dev container with Docker inside, running a ping-pong app, Jenkins and Postgres behind nginx.

## Run

On your machine:

```bash
cp -n .env.example .env      # then set POSTGRES_PASSWORD in .env
docker build -t dev-env .
docker run --rm -it --privileged --name dev-env \
  -p 127.0.0.1:8080:8080 \
  -v "$PWD":/workspace \
  -v dev-env-docker:/var/lib/docker \
  dev-env
```

Then, inside the container:

```bash
docker compose up -d --build --wait
```

## Open

| Address | Login |
|---|---|
| App: http://localhost:8080/ | none |
| Jenkins: http://localhost:8080/jenkins/ | `admin` / `admin` (set in `.env`) |

Change the Jenkins password before sharing port 8080 with anyone.

## Commands

Run inside the container:

| Task | Command |
|---|---|
| Start or apply changes | `docker compose up -d --build --wait` |
| Status | `docker compose ps` |
| Logs | `docker compose logs -f jenkins` |
| Database shell | `docker compose exec postgres psql -U dev` |
| Stop | `docker compose down` |
| Stop and **delete all data** | `docker compose down -v` |

Open another shell from your machine: `docker exec -it dev-env bash`

## Configure

- **Jenkins settings and jobs:** `jenkins/casc/jenkins.yaml`
- **Jenkins plugins:** `jenkins/plugins.txt`
- **Routes:** `nginx/default.conf.template`, then `docker compose restart nginx`
