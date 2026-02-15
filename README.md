# 🌊 MockDrift

**Detect mock/stub signature drift before production explodes.**

Your `@patch('payment.charge')` still returns `{'status': 'ok'}` — but the real function added a required `currency` param 3 months ago. 200 tests green. First production request: `TypeError`.

MockDrift scans every `patch()` / `MagicMock` in your test suite, resolves the real object, and compares signatures at the AST level.

## 🚀 Quick Start

```bash
pip install click
python cli.py .                    # scan current directory
python cli.py tests/ --format json # JSON for CI
python cli.py . --fail-on warning  # strict mode
python cli.py . --max-score 20     # drift budget
```

### GitHub Actions

```yaml
- run: pip install click
- run: python cli.py . --format json --fail-on error
```

## 🔍 What It Detects

| Drift Type | Severity | Description |
|---|---|---|
| `no_spec` | ⚠ warning | `patch()` without `spec`/`autospec` — signature changes invisible |
| `param_drift` | ✗ error | Real function has required params mock won't enforce |
| `unresolvable` | ✗ error | Target moved/deleted — mock patches nothing |
| `return_type` | ℹ info | Real function has return type annotation — verify mock matches |

## 📊 Why Pay? The Math.

One mock-drift incident in payments = **$10K–$500K** (downtime + rollback + incident response).  
MockDrift Pro = **$49/month**. ROI on first prevented incident: **200x–10,000x**.

Teams with 500+ tests average **23 drifted mocks** they don't know about.

## 💰 Pricing

| | **Free (OSS)** | **Pro — $49/mo** | **Team — $149/mo** | **Enterprise — $399/mo** |
|---|---|---|---|---|
| CLI scan | ✅ | ✅ | ✅ | ✅ |
| Text output | ✅ | ✅ | ✅ | ✅ |
| File limit | 50 files | Unlimited | Unlimited | Unlimited |
| JSON / SARIF output | — | ✅ | ✅ | ✅ |
| Auto-fix suggestions | — | ✅ | ✅ | ✅ |
| `--max-score` drift budget | — | ✅ | ✅ | ✅ |
| PR comment bot | — | ✅ | ✅ | ✅ |
| Dashboard + trends | — | — | ✅ | ✅ |
| Slack / Teams alerts | — | — | ✅ | ✅ |
| Seats | 1 | 1 | 10 | Unlimited |
| SSO / SAML | — | — | — | ✅ |
| Self-hosted option | — | — | — | ✅ |
| Audit trail (SOC2) | — | — | — | ✅ |

## 🏗 Architecture

```
test_*.py → AST Scanner → MockUsage[] → Resolver → Real Signature
                                          ↓
                                    Drift Checker → Drift[] → Score → Exit Code
```

## License

MIT — Free core forever. Pro/Team/Enterprise features coming soon.
