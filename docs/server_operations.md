# Server Operations – Streamlit Application

This document lists operational commands for maintaining the Streamlit server.

## Connect to the server

```bash
ssh <USER>@<SERVER_IP>
```

## Navigate to application

```bash
cd <APP_PATH>
```

## Activate virtual environment

```bash
source venv/bin/activate
```

Deactivate:

```bash
deactivate
```

## Update application code

```bash
git pull origin main
```

Restart application:

```bash
sudo systemctl restart streamlit-app
```

## systemd service management

Check status:

```bash
sudo systemctl status streamlit-app
```

Restart:

```bash
sudo systemctl restart streamlit-app
```

Stop:

```bash
sudo systemctl stop streamlit-app
```

Start:

```bash
sudo systemctl start streamlit-app
```

Reload systemd after service changes:

```bash
sudo systemctl daemon-reload
```

## View logs

Last logs:

```bash
journalctl -u streamlit-app -n 100
```

Real-time logs:

```bash
journalctl -u streamlit-app -f
```

## Check Nginx configuration

```bash
nginx -t
```

Reload Nginx:

```bash
sudo systemctl reload nginx
```

## View Nginx logs

Error log:

```bash
tail -f /var/log/nginx/error.log
```

Access log:

```bash
tail -f /var/log/nginx/access.log
```

## Check open ports

```bash
ss -tulpn
```

## Check disk space

```bash
df -h
```

## Check server load

```bash
top
```