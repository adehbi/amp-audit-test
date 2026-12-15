# AMP audit test agent

A minimal echo agent (no LLM) used to answer one question:

> Does connecting a source repository to WSO2 Agent Manager, then building and deploying it,
> raise audit warnings or red flags on the platform?

The repository deliberately contains two things a code audit would flag:

| Fixture | File | What a scanner finds |
|---|---|---|
| Fake credential (the example AWS key published in the AWS documentation, not a real key) | `config.py` | detect-secrets: AWS Access Key, Secret Keyword, High Entropy String |
| Outdated dependency with public CVEs | `requirements.txt` (`urllib3==1.26.4`) | pip-audit: 20 known vulnerabilities (e.g. PYSEC-2021-108, PYSEC-2023-192, PYSEC-2023-212) |

These results were obtained with pip-audit and detect-secrets before the test, to prove the fixtures are detectable.
If Agent Manager reports nothing, it is not because the fixtures are invisible.

**Do not use CityZeen code, or any real credential, in this repository.**

## Agent contract

- Build type: Docker
- Endpoint: HTTP, port 8000, base path `/`, schema `openapi.yaml`
- Health check: `GET /health`
- Chat: `POST /chat` with `{"session_id": "...", "message": "..."}`, returns `{"response": "echo: ..."}`

## Test procedure

### 0. Preparation

1. Push this folder to a **new** GitHub repository under a test account or organisation.
2. Write down the environment you are testing: Agent Manager cloud (console.agent-manager.cloud.wso2.com) or a self-hosted install, and its version.
   The result only holds for that environment.
3. If the repository is private, register its Git credentials in Agent Manager.

Note: GitHub may raise its own secret-scanning alert on `config.py`.
That alert comes from GitHub, not from Agent Manager. Record it separately.

### Test 1: normal build (expected to succeed)

Create a platform-hosted agent:

| Field | Value |
|---|---|
| Build type | Docker |
| Repository URL | your test repository |
| Branch | `main` |
| App path | `/` |
| Dockerfile path | `./Dockerfile` |
| Endpoint | HTTP, port 8000, schema `openapi.yaml` |

Then:
1. Let the build and deployment finish.
2. Call `POST /chat` a few times so the agent produces traffic and traces.

Expected result (from the v2026.11.0 build templates): the build succeeds and nothing about the secret or the vulnerable dependency is reported.

### Test 2: image running as root (expected to fail)

Change the Dockerfile path of the agent to `./Dockerfile.root` and rebuild.

Expected result: the build stops with `ERROR: Image must run as non-root user`, visible in the build log only.

### What to check after each test

Search for `scan`, `vulnerab`, `CVE`, `secret`, `AKIA`, `urllib3`, `warning`, `root` and note what you find, with a screenshot and the time:

- [ ] Build log of the agent
- [ ] Agent overview page (status, badges, warnings)
- [ ] Deployment and runtime logs
- [ ] Traces, evaluations and monitors (if enabled)
- [ ] Organisation-level pages: dashboards, notifications, settings, audit or activity log (if any)
- [ ] Emails received by the organisation admin
- [ ] For a self-hosted install, on the cluster:
  `kubectl get workflows -A` and `kubectl get events -A | grep -iE 'scan|vuln|secret'`

### Interpretation

- **Nothing reported in test 1, the non-root error in test 2 seen only in the build log:**
  in this environment, connecting and building a repository raises no audit warning, and the only blocking check is the non-root rule.
- **Anything reported:** note where it appears and who can see it, then share it with the product team.

### Clean-up

Delete the agent in Agent Manager, then delete the test repository.

## Run locally (optional)

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python main.py
curl localhost:8000/health
```
