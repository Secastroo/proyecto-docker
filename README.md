# 🐳 Entorno de desarrollo con contenedores Docker

**Universidad del Valle, Sede Tuluá. Ingeniería de Sistemas**
**Integrantes:** Velandia, Alejo, Castro

## 1. Descripción del proyecto

Entorno controlado basado en contenedores Docker sobre Windows con WSL2 (Ubuntu), orquestado con Docker Compose. Integra seis servicios que se comunican por una red Docker compartida:

| Servicio | Tecnología | Puerto (host) | Responsable |
|---|---|---|---|
| Servidor web | Nginx | 8080 | Velandia |
| API | Node.js + Express | 3000 | Velandia |
| Base de datos | PostgreSQL 16 | 5432 | Alejo |
| Administrador de BD | pgAdmin 4 | 5050 | Alejo |
| Notebooks | Jupyter Lab | 8888 | Alejo |
| **Monitor de recursos** | **Python + Flask + psutil** | **5001** | **Castro** |

## 2. Arquitectura del entorno

```
                        Windows 10/11
   ┌──────────────────────────────────────────────────────┐
   │  Navegador  ──►  localhost:8080 / 3000 / 5050 /      │
   │                  8888 / 5001                         │
   │                                                      │
   │   WSL2 (Ubuntu) + Docker Engine                      │
   │   ┌────────────────────────────────────────────┐     │
   │   │        Red Docker: red_taller (bridge)     │     │
   │   │                                            │     │
   │   │  nginx ──► node-api ──► postgres ◄── pgadmin     │
   │   │                            ▲                │     │
   │   │                         jupyter             │     │
   │   │                                            │     │
   │   │  monitor (Flask + psutil)                  │     │
   │   └────────────────────────────────────────────┘     │
   └──────────────────────────────────────────────────────┘
```

- Todos los contenedores pertenecen a la red `red_taller`.
- Dentro de la red, los contenedores se comunican **por el nombre del servicio** (por ejemplo, `postgres`), no por `localhost`.
- Las credenciales se guardan en `.env` (no se sube a GitHub; se incluye `.env.example`).

### Estructura del repositorio

```
proyecto-docker/
├── docker-compose.yml
├── .env.example
├── nginx/          Dockerfile, configuración y página HTML
├── node-api/       API Express
├── monitor/        App de monitoreo (Flask + frontend)
├── jupyter/        Dockerfile y notebooks
├── docs/           Guía y capturas
└── README.md
```

## 3. Requisitos previos

- Windows 10 (2004 o superior) o Windows 11, con virtualización activada en la BIOS.
- WSL2 con Ubuntu.
- Docker Engine y Docker Compose (dentro de Ubuntu).
- Git y una cuenta de GitHub.

## 4. Pasos de instalación

### 4.1 WSL2 y Ubuntu (PowerShell como administrador)

```powershell
wsl --install --no-distribution
```

Reiniciar el PC y luego:

```powershell
wsl --install -d Ubuntu
wsl -l -v
```

El nombre de usuario de Linux debe ir en minúsculas. `wsl -l -v` debe mostrar Ubuntu con VERSION 2.

### 4.2 Activar systemd (Ubuntu)

```bash
cat /etc/wsl.conf
```

Si no aparece `systemd=true`:

```bash
sudo tee /etc/wsl.conf > /dev/null <<'EOT'
[boot]
systemd=true
EOT
```

Reiniciar la distro desde PowerShell con `wsl --shutdown` y volver a entrar con `wsl`.

### 4.3 Docker Engine, Compose y Git (Ubuntu)

```bash
sudo apt update
sudo apt install -y ca-certificates curl git
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker $USER
```

Cerrar y volver a abrir Ubuntu, y luego:

```bash
sudo systemctl start docker
sudo systemctl enable docker
docker --version
docker compose version
git --version
docker run hello-world
```

<!-- DESCOMENTAR cuando estén las capturas 01 a 04
![Verificación de WSL2: Ubuntu en versión 2](docs/capturas/01-wsl-version.png)
![Versiones instaladas de Docker, Docker Compose y Git](docs/capturas/02-versiones.png)
![Contenedor hello-world ejecutándose correctamente](docs/capturas/03-hello-world.png)
![Repositorio publicado en GitHub con la estructura inicial](docs/capturas/04-repo-github.png)
-->

### 4.4 Clonar y levantar el proyecto

```bash
cd ~
git clone https://github.com/Secastroo/proyecto-docker.git
cd proyecto-docker
cp .env.example .env
docker compose up -d --build
docker ps
```

Importante: trabajar dentro del sistema de archivos de Linux (`~`), no en `/mnt/c`.

## 5. Servicios

### 5.1 Monitor de recursos del sistema (Castro)

Aplicación web que muestra en tiempo real el uso de CPU, memoria RAM, disco y red del sistema donde corre Docker.

**Tecnologías**
- Backend: Python 3.12, Flask, psutil y gunicorn.
- Frontend: HTML, CSS y JavaScript con Chart.js (cargado desde CDN, requiere internet).
- Contenedor: imagen `python:3.12-slim`.

**Cómo funciona**
1. `psutil` lee las métricas del sistema operativo.
2. Flask las expone como JSON en `/api/stats`.
3. El frontend consulta ese endpoint cada 2 segundos, actualiza las tarjetas y dibuja las gráficas (se conservan los últimos 30 puntos).
4. El indicador de color de las barras cambia según el uso: verde (menos de 60%), amarillo (menos de 85%) y rojo (85% o más).

**Rutas**

| Ruta | Descripción |
|---|---|
| `/` | Interfaz web con tarjetas y gráficas |
| `/api/stats` | JSON con CPU (total, por núcleo, carga), RAM, swap, disco, red y uptime |
| `/health` | Estado del servicio (`{"status": "ok"}`) |

**Archivos** (carpeta `monitor/`)
- `app.py`: backend Flask.
- `templates/index.html`: interfaz.
- `requirements.txt`: dependencias.
- `Dockerfile`: construcción de la imagen.

**Acceso:** http://localhost:5001

**Nota:** el monitor mide el sistema donde corre Docker, es decir, la máquina virtual de WSL2, no todo Windows. Por eso el campo `os` muestra el kernel `microsoft-standard-WSL2` y el `hostname` es el ID del contenedor.

**Evidencias**

Construcción y despliegue. Se valida el `docker-compose.yml`, se crea la red `proyecto-docker_red_taller` y el contenedor `monitor` queda en ejecución publicando el puerto 5001 del host hacia el 5000 del contenedor.

![Construcción y despliegue del monitor con Docker Compose](docs/capturas/05-monitor-docker-ps.png)

Verificación del servicio. A la derecha, el endpoint JSON `/api/stats` responde con las métricas medidas desde dentro del contenedor. A la izquierda, la interfaz web accesible desde el navegador de Windows en `http://localhost:5001`, con tarjetas de uso y gráficas en tiempo real.

![API JSON e interfaz web del monitor](docs/capturas/06-07-monitor-api-y-web.png)

Prueba bajo carga. Se lanzaron 8 procesos `yes > /dev/null` para saturar 8 de los 16 núcleos y se detuvieron con `pkill yes`. La gráfica de CPU sube cerca del 50% y regresa a ~0%, confirmando que las métricas se actualizan en tiempo real.

![Gráfica de CPU reaccionando a una carga de prueba](docs/capturas/08-monitor-carga-cpu.png)

### 5.2 Servidor web y API Node.js (Velandia)

**Nginx** sirve la página principal con los datos de los integrantes y actúa como proxy inverso: las peticiones a `/api/` las reenvía al contenedor `node-api`. **Node.js con Express** expone una API JSON y se conecta a PostgreSQL usando el nombre del servicio (`postgres`) como host.

**Tecnologías**
- Nginx (imagen `nginx:alpine`).
- Node.js 20 con Express y la librería `pg` (imagen `node:20-alpine`).

**Rutas**

| Ruta | Descripción |
|---|---|
| `http://localhost:8080` | Página web servida por Nginx |
| `http://localhost:8080/api/info` | API a través del proxy de Nginx |
| `http://localhost:3000/api/info` | API Node.js directa, con datos del proyecto en JSON |
| `http://localhost:3000/api/db` | Prueba la conexión con PostgreSQL |

**Archivos**
- `nginx/`: `Dockerfile`, `nginx.conf` e `index.html`.
- `node-api/`: `Dockerfile`, `package.json` y `server.js`.

**Evidencias**

Contenedores `nginx`, `node-api` y `monitor` en ejecución:

![Contenedores en ejecución](docs/capturas/16-docker-ps-nginx-node.png)

Página servida por Nginx en el puerto 8080:

![Página web de Nginx](docs/capturas/17-nginx-web.png)

Endpoint JSON de la API Node.js en el puerto 3000:

![API Node.js devolviendo JSON](docs/capturas/18-api-info.png)

Nginx reenviando la petición a la API (proxy inverso):

![Prueba del proxy con curl](docs/capturas/19-curl-proxy.png)

### 5.3 PostgreSQL, pgAdmin y Jupyter Lab (Alejo)

Se despliegan tres servicios de datos dentro de la red red_taller: *PostgreSQL* como base de datos, *pgAdmin 4* como administrador gráfico y *Jupyter Lab* para notebooks que consultan la base. Los tres leen sus credenciales del archivo .env.

*Tecnologías*
- PostgreSQL 16 (imagen postgres:16) con volumen pgdata para que los datos persistan.
- pgAdmin 4 (imagen dpage/pgadmin4).
- Jupyter Lab (imagen propia construida desde python:3.12-slim, con psycopg2-binary y pandas).

*Acceso*

| Servicio | URL / Puerto |
|---|---|
| PostgreSQL | localhost:5432 (host postgres dentro de la red) |
| pgAdmin 4 | http://localhost:5050 |
| Jupyter Lab | http://localhost:8888 |

*Archivos*
- docker-compose.yml: servicios postgres, pgadmin y jupyter, y el volumen pgdata.
- jupyter/Dockerfile: construcción de la imagen de Jupyter.
- jupyter/notebooks/prueba.ipynb: notebook de prueba con conexión a PostgreSQL.

*Evidencias*

Los tres servicios en ejecución:

![Contenedores de base de datos en ejecución](docs/capturas/10-docker-ps-db.png)

Consulta directa a PostgreSQL desde el contenedor:

![Consulta con psql](docs/capturas/11-postgres-psql.png)

Volumen pgdata que garantiza la persistencia de los datos:

![Volumen de PostgreSQL](docs/capturas/12-volumen-pgdata.png)

pgAdmin con el servidor postgres registrado y conectado (host postgres, no localhost):

![pgAdmin conectado a PostgreSQL](docs/capturas/13-pgadmin-conectado.png)

Jupyter Lab con el notebook de prueba:

![Jupyter Lab](docs/capturas/14-jupyter-lab.png)

Notebook consultando PostgreSQL desde Jupyter:

![Consulta desde Jupyter](docs/capturas/15-jupyter-consulta.png)

## 6. Comandos de administración utilizados

| Comando | Para qué sirve |
|---|---|
| `docker compose up -d --build` | Construye las imágenes y levanta los servicios en segundo plano |
| `docker compose down` | Detiene y elimina los contenedores y la red (agregar `-v` borra también los volúmenes) |
| `docker compose config` | Valida y muestra el `docker-compose.yml` ya interpretado |
| `docker ps` | Lista los contenedores en ejecución |
| `docker logs monitor` | Muestra los registros de un contenedor |
| `docker exec -it monitor bash` | Abre una terminal dentro del contenedor |
| `docker network ls` | Lista las redes Docker |
| `docker volume ls` | Lista los volúmenes |
| `docker compose restart monitor` | Reinicia un servicio |
| `curl http://localhost:5001/api/stats` | Prueba el endpoint JSON del monitor |
| `yes > /dev/null &` / `pkill yes` | Genera y detiene carga de CPU de prueba |

## 7. Errores comunes

| Error | Solución |
|---|---|
| `Invalid username` al crear el usuario de Ubuntu | Usar solo minúsculas, dígitos, `_` y `-` |
| `Cannot connect to the Docker daemon` | `sudo systemctl start docker` y revisar que systemd esté activo |
| `permission denied` con Docker | Cerrar y reabrir Ubuntu tras `usermod -aG docker $USER` |
| `port is already allocated` | Otro programa usa el puerto; cambiarlo en `docker-compose.yml` |
| Gráficas vacías en el monitor | Falta internet para cargar Chart.js desde el CDN |
| `403` al hacer `git push` | Aceptar la invitación al repositorio y repetir `gh auth login` con navegador |

## 8. Buenas prácticas aplicadas

- El archivo `.env` está en `.gitignore`; solo se publica `.env.example`.
- Cada integrante trabajó en su propia rama y se integró a `main` por merge.
- Una red Docker propia para que los contenedores se resuelvan por nombre.
- El `Dockerfile` copia `requirements.txt` antes que el código para aprovechar la caché de capas.
- `restart: unless-stopped` para que los servicios se recuperen solos.
