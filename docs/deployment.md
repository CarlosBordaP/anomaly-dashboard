# Deployment Guide – Streamlit Application

This document explains how to deploy the Streamlit application on a Linux server using:

- Python virtual environment
- systemd service
- Nginx reverse proxy
- SSL via Certbot

## 1. Server Requirements

- Linux server (CentOS / Rocky / Ubuntu)
- Python 3.x installed
- Nginx installed
- Git installed
- Certbot installed

## 2. Clone the repository

```bash
cd /home/<USER>
git clone <REPO_URL>
cd <APP_PATH>
```

## 3. Create Python virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 4. Configure environment variables

Create `.env` file:

```bash
nano .env
```

Example:

```
API_KEY=xxxxx
DB_HOST=xxxxx
DB_PASSWORD=xxxxx
```

Secure the file:

```bash
chmod 600 .env
```

## 5. Test Streamlit locally

```bash
source venv/bin/activate
streamlit run app.py --server.port 8501
```

## 6. Create systemd service

Create:

```bash
sudo nano /etc/systemd/system/streamlit-app.service
```

Example:

```
[Unit]
Description=Streamlit App
After=network.target

[Service]
User=<USER>
Group=<USER>
WorkingDirectory=<APP_PATH>
Environment="PATH=<APP_PATH>/venv/bin"
ExecStart=<APP_PATH>/venv/bin/streamlit run app.py --server.port 8501 --server.address 127.0.0.1
Restart=always

[Install]
WantedBy=multi-user.target
```

Reload systemd:

```bash
sudo systemctl daemon-reload
sudo systemctl enable streamlit-app
sudo systemctl start streamlit-app
```

## 7. Configure Nginx

Create:

```bash
sudo nano /etc/nginx/conf.d/streamlit.conf
```

Example:

```
server {
    listen 80;
    server_name <DOMAIN>;

    location / {
        proxy_pass http://127.0.0.1:8501;
        proxy_http_version 1.1;

        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;

        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

Test and reload:

```bash
nginx -t
sudo systemctl reload nginx
```

## 8. Install SSL certificate

```bash
sudo certbot --nginx -d <DOMAIN>
```

Test renewal:

```bash
sudo certbot renew --dry-run
```