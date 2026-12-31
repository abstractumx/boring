# API Keys & Credentials Security Guide

## 🔒 Secure Setup

### Files & Permissions

| File | Purpose | Git Tracked | Permissions | Notes |
|---|---|---|---|---|
| `.env` | **Live secrets** | ❌ NO (in .gitignore) | `0600` (read-only) | Your actual API keys - never commit |
| `env.example` | **Template** | ✅ YES | Public | Placeholders only. Copy this to .env and fill in values |
| `.gitignore` | **Protection rules** | ✅ YES | Public | Ignores every `.env*` file, so none can be tracked |

### Setup Instructions

1. **Copy template to live config**:
   ```bash
   cp env.example .env
   ```

2. **Add your actual API keys** to `.env`:
   ```bash
   nano .env
   # Edit and save with your real keys
   ```

3. **Verify .env is not tracked**:
   ```bash
   git status
   # Should show ".env" in .gitignore, not in staged changes
   ```

4. **Set restrictive permissions** (optional but recommended):
   ```bash
   chmod 0600 .env
   ```

---

## 🚨 What NOT to Do

❌ **Never**:
- Commit `.env` to Git
- Share API keys in Slack, email, or documents
- Paste keys into code comments
- Push keys to public repositories
- Log or print API keys
- Add keys to commit messages

❌ **Never commit** these files:
- `.env` (live credentials)
- `*.key` or `*.pem` (private keys)
- `secrets.json` (credential files)
- `credentials.json` (auth tokens)

---

## ✅ Best Practices

### 1. Use .env for Local Development
```bash
make up            # exports .env into its own shell, then starts the API and the Founder console
make up CAP=1      # same, and no model call may take today's spend over 1 USD
make console       # starts both WITHOUT reading .env: no key, nothing can be spent
```

`make up` is the only way the key reaches the API (decision D-026). It prints whether a key was found, never the
key. For the `chef` CLI, export the file in your own shell first: `set -a; source .env; set +a`.

### 2. Environment Variables for Production/CI
```bash
# Set via environment, not files
export ANTHROPIC_API_KEY="sk-ant-..."
export OPENAI_API_KEY="sk-..."

python3.11 -m pizzaforge.kitchen.main watch
```

### 3. Rotate Keys Regularly
- Change API keys every 90 days
- Immediately rotate if exposed
- Use separate keys for dev/staging/prod

### 4. Monitor Usage
- Check API console for unexpected usage
- Set usage alerts on both Anthropic and OpenAI
- Review cost logs: `.claude/cost_logs/`

### 5. Access Control
- Only share `env.example` (not `.env`)
- Use `.gitignore` to prevent accidents
- Keep `.env` on your local machine only

---

## 🔍 How to Check if Key is Exposed

### Check Git History
```bash
# Search git history for API key patterns
git log -p -S "sk-ant-" -- .
git log -p -S "sk-proj-" -- .

# If found, the key is COMPROMISED - rotate immediately
```

### If You Accidentally Committed
1. **Immediately revoke the key** in API console
2. **Generate a new key**
3. **Update .env** with new key
4. **Remove from git history** (destructive):
   ```bash
   git filter-branch --tree-filter 'rm -f .env' HEAD
   git push --force-with-lease
   ```

---

## 📋 How the key is loaded (updated 2026-12-31)

The code reads the key from **environment variables only** (`ANTHROPIC_API_KEY`). Nothing in this repository
loads `.env` by itself:

| Program | Where the key comes from |
|---|---|
| Dashboard API and Orchestrator DAO cycle | The environment exported by `make up` (or `make cycle`) |
| `chef` CLI | The shell you run it from |
| Tests | No key: the client is replaced by a fake |

Without a key the API still starts: messages are queued, "Run cycle" answers 409 and nothing is spent.

**Why the API switches Flask's `.env` loading off.** With `python-dotenv` installed, Flask reads the nearest
`.env` on its own when `app.run()` starts. Until 2026-12-31 this meant that any API started from the repository
held the key, whoever started it. `founder_dashboard_server.serve()` now passes `load_dotenv=False`, and a test
checks it.

## 🌐 The API answers only this machine (2026-12-31)

The API has no login and a message can now spend money, so:

- it listens on `127.0.0.1` only;
- it refuses any request whose `Host` is not `localhost` / `127.0.0.1` (a foreign name pointed at this machine);
- it refuses any request whose `Origin` is another site (a web page open in your browser calling it);
- only pages served from this machine may read its answers (CORS).

Every model call is also bounded by the per-cycle and daily USD caps in `.claude/config.yaml`.

---

## 🛡️ API Key Rotation Checklist

**Every 90 days:**
- [ ] Go to https://console.anthropic.com/
- [ ] Generate new Anthropic key
- [ ] Go to https://platform.openai.com/api-keys
- [ ] Generate new OpenAI key
- [ ] Update `.env` file locally
- [ ] Test: `python3.11 -m pizzaforge.kitchen.main watch --once`
- [ ] Verify in dashboard that bakes execute
- [ ] Delete old keys from API consoles

---

## 🚨 Emergency: Key Compromised

**Immediate actions** (within 5 minutes):

1. **Revoke exposed key**:
   - Anthropic: https://console.anthropic.com/ → revoke key
   - OpenAI: https://platform.openai.com/api-keys → revoke key

2. **Generate new keys**:
   - Create fresh Anthropic API key
   - Create fresh OpenAI API key

3. **Update .env**:
   ```bash
   nano .env
   # Paste new keys
   ```

4. **Restart watch daemon**:
   ```bash
   pkill -f "chef watch"
   python3.11 -m pizzaforge.kitchen.main watch
   ```

5. **Review usage**:
   - Check Anthropic console for unauthorized calls
   - Check OpenAI console for unauthorized calls
   - Note dates/times of exposure for audit

6. **Notify team** (if applicable):
   - Alert other developers
   - Update shared documentation

---

## 💾 Backup Strategy

**Never backup .env to cloud storage** (Dropbox, Google Drive, iCloud, etc.).

**Safe backup** (if needed):
- Keep in encrypted password manager (1Password, Bitwarden)
- Store in local encrypted folder only
- Or: Just keep the API keys in the console and regenerate when needed

---

## 🔐 File Permissions Reference

```bash
# Check current permissions
ls -la .env

# Should show: -rw------- (0600)
# Means: owner read/write, group none, other none

# Set secure permissions
chmod 0600 .env

# Verify
ls -la .env
```

---

## 📝 Team Guidelines

### For Solo Development
- Keep `.env` locally only
- Use `env.example` in Git (placeholders only)
- Rotate keys every 90 days

### For Team Development
- **Never share .env via email or Slack**
- Use password manager to share keys securely
- Each developer gets their own key (if possible)
- Log all API usage to `.claude/cost_logs/` for audit

### For CI/CD Pipelines
- Use **GitHub Secrets** (if using GitHub Actions)
- Use **environment variables** set by CI platform
- Never commit `.env` to CI config files
- Rotate CI keys monthly

---

## ✅ Verification Checklist

Run this to verify your setup is secure:

```bash
# 1. Check .env is not in Git
git status | grep .env
# Should show: nothing (or ".env" in .gitignore)

# 2. Check .gitignore exists
test -f .gitignore && echo "✓ .gitignore found" || echo "✗ Missing"

# 3. Check .env exists
test -f .env && echo "✓ .env found" || echo "✗ Missing"

# 4. Check permissions (should be 0600)
stat -c "%a" .env 2>/dev/null || stat -f "%OLp" .env

# 5. Test keys work
ANTHROPIC_API_KEY=$(grep ANTHROPIC_API_KEY .env | cut -d= -f2)
echo "✓ Anthropic key length: ${#ANTHROPIC_API_KEY}"
```

---

## 📞 Support

**If you suspect a key is exposed:**
1. Revoke immediately in API console
2. Update `.env` with new key
3. Restart the stack: `make up`
4. No other action needed (keys are not stored in code or Git)

**Questions?**
- Review `env.example` for format
- Check CLAUDE.md for project guidelines
- Contact API provider support if keys are locked

---

**Last Updated**: 2026-12-31  
**Status**: ✅ Secure by default
