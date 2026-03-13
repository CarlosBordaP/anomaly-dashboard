# Troubleshooting Guide – Streamlit Deployment

This document helps diagnose common issues when running the Streamlit application.

## Application not starting

Check service status:

```bash
sudo systemctl status streamlit-app
```

View logs:

```bash
journalctl -u streamlit-app -n 100
```

Common causes:

- Python dependencies missing
- incorrect path in systemd service
- virtual environment not activated

## Streamlit service restarting repeatedly

Check logs:

```bash
journalctl -u streamlit-app -f
```

Possible causes:

- wrong user in systemd service
- invalid working directory
- missing environment variables

## Port already in use

Check port:

```bash
ss -tulpn | grep 8501
```

Kill conflicting process if necessary.

## Nginx returning 502 error

Possible cause: Streamlit not running.

Check:

```bash
sudo systemctl status streamlit-app
```

Check Nginx config:

```bash
nginx -t
```

Reload:

```bash
sudo systemctl reload nginx
```

## SSL certificate errors

Check certbot logs:

```bash
sudo certbot certificates
```

Test renewal:

```bash
sudo certbot renew --dry-run
```

## DNS issues

Verify domain resolves correctly:

```bash
dig +short <DOMAIN>
```

or

```bash
nslookup <DOMAIN>
```

## Application accessible locally but not via domain

Check:

- Nginx config
- firewall rules
- DNS configuration

Verify server responds:

```bash
curl -I http://<DOMAIN>
```

## Check firewall

```bash
firewall-cmd --list-all
```

Allow HTTP/HTTPS if needed:

```bash
firewall-cmd --permanent --add-service=http
firewall-cmd --permanent --add-service=https
firewall-cmd --reload
```