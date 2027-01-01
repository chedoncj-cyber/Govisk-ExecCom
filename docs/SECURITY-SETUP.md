# Security Setup Guide — GovRisk ExecCom

Steps requiring external accounts or Render dashboard access.
Everything in this file is a one-time configuration task.

---

## 1. Enable TOTP MFA (15 minutes — highest impact)

TOTP code is already built into the portal. You just need the secret.

**Step 1 — Generate a TOTP secret:**
```bash
# Log in to the portal admin account, then visit:
GET /api/admin/totp-setup
# Returns: { secret, uri, qr_hint }
# Copy the `uri` value
```

**Step 2 — Scan the URI with an authenticator:**
- Google Authenticator, Authy, or 1Password
- Scan the QR code / paste the provisioning URI

**Step 3 — Add to Render:**
- Render dashboard → govisk-execcom-portal → Environment
- Add: `PORTAL_TOTP_SECRET = <base32 secret from step 1>`
- Redeploy

From next login: users must enter their 6-digit code alongside password.

---

## 2. Migrate API Keys to Doppler (2 hours — eliminates key exposure risk)

**Step 1 — Create Doppler account:** https://doppler.com (free tier)

**Step 2 — Create a project:**
```
Project name: govisk-execcom
Environment:  production
```

**Step 3 — Add all secrets to Doppler:**
Copy every env var from Render → Doppler production environment.
Key names stay identical — no code changes.

**Step 4 — Generate a Doppler service token:**
Doppler → govisk-execcom → production → Access → Service Tokens → Generate

**Step 5 — Replace Render env vars:**
- Delete all secret env vars from Render dashboard
- Add ONE env var: `DOPPLER_TOKEN = <service token from step 4>`
- Add startup command: `doppler run -- uvicorn api.gateway:app --host 0.0.0.0 --port $PORT`

Install doppler CLI in your Dockerfile or Render build command:
```bash
# render build command (before existing start command):
curl -Ls https://cli.doppler.com/install.sh | sh
```

From this point: secrets live in Doppler. Render only holds the service token.

---

## 3. Cloudflare WAF + Tunnel (30 minutes — hides origin IP + WAF protection)

### 3a — WAF (DNS proxy mode)

**Step 1 — Add site to Cloudflare:** https://cloudflare.com → Add a Site
- Use the domain pointing to your Render app

**Step 2 — Change NS records:**
Your domain registrar → update nameservers to Cloudflare's (shown in onboarding)

**Step 3 — Enable proxy (orange cloud):**
Cloudflare → DNS → ensure the A/CNAME record is "Proxied" (orange cloud, not grey)

**Step 4 — Enable WAF:**
Cloudflare → Security → WAF → Managed Rules → Enable OWASP Core Rule Set

This immediately puts Cloudflare's WAF between the internet and Render.

### 3b — Cloudflare Tunnel (hides Render IP entirely — optional but recommended)

**Step 1 — Install cloudflared on Render:**
Add to your `render.yaml` or Dockerfile build step:
```bash
curl -L --output cloudflared.deb \
  https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
dpkg -i cloudflared.deb
```

**Step 2 — Authenticate:**
```bash
cloudflared tunnel login
```

**Step 3 — Create tunnel:**
```bash
cloudflared tunnel create govisk-execcom
```

**Step 4 — Create tunnel config** (`~/.cloudflared/config.yml`):
```yaml
tunnel: <TUNNEL_ID>
credentials-file: /root/.cloudflared/<TUNNEL_ID>.json

ingress:
  - hostname: govisk-execcom-portal.onrender.com
    service: http://localhost:8000
  - service: http_status:404
```

**Step 5 — Route DNS:**
```bash
cloudflared tunnel route dns govisk-execcom govisk-execcom-portal.onrender.com
```

**Step 6 — Run tunnel as service:**
Add to Render start command alongside uvicorn:
```bash
cloudflared tunnel run govisk-execcom &
uvicorn api.gateway:app --host 0.0.0.0 --port $PORT
```

Result: Render's IP is never exposed publicly. All traffic routes through Cloudflare's network.

---

## 4. Email Alerts for Login Anomaly Detection (already coded — env vars only)

The login anomaly detection code is live. To enable email alerts:

Add to Render environment:
```
SMTP_HOST  = smtp.gmail.com          # or your SMTP server
SMTP_PORT  = 587
SMTP_USER  = your@gmail.com
SMTP_PASS  = <app-specific password> # Gmail: Settings → Security → App Passwords
SMTP_FROM  = alerts@govisk.com
ALERT_EMAIL = cj@govisk.com          # who receives the alert
```

When a user logs in from a new IP or new browser, an email fires immediately.

---

## 5. GitHub Actions Security Scanning (already configured — just push)

The `.github/workflows/security.yml` and `.github/dependabot.yml` files are committed.
They activate automatically on the next push to `main`.

What runs:
- **pip-audit**: scans requirements.txt for CVEs on every PR + weekly
- **Dependabot**: opens PRs for dependency updates every Monday
- **Unit tests**: all tests in `tests/unit/` on every PR
- **BOLA tests**: `tests/unit/test_bola_rls.py` on every PR

No action needed — it's live after the next push.

---

## Summary Checklist

| Fix | Code done? | Action needed |
|---|---|---|
| TOTP MFA | Yes | Set `PORTAL_TOTP_SECRET` in Render |
| Doppler secrets | — | Create Doppler account + migrate keys |
| Cloudflare WAF | — | Add site to Cloudflare, enable proxy |
| Cloudflare Tunnel | — | cloudflared tunnel create + config |
| Email anomaly alerts | Yes | Set `SMTP_*` + `ALERT_EMAIL` in Render |
| GitHub Actions CI | Yes | Auto-activates on next push |
| Dependabot | Yes | Auto-activates on next push |
| LLM injection classifier | Yes | Deployed — no action |
| Nonce-based CSP | Yes | Deployed — no action |
| BOLA/RLS tests | Yes | Deployed — runs in CI |
