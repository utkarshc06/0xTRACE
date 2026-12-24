# 0xTRACE · Hosted synthetic demonstration

**[Open the verified public demo](https://zeroxtrace-demo.onrender.com/)** · [Deployment checks](release-checklist.md)

The public service serves synthetic data only. Both source repositories remain private. The original workstation collector, credentials, database and local Ollama service stay in the private lab. Use the existing Render service for approved updates. Documentation-only commits require no redeployment.

## Runtime

A single FastAPI process serves the Vite bundle and a synthetic snapshot. React and the API share one HTTPS origin. Render terminates TLS and supplies the public hostname and internal port. The [native runtime](https://render.com/docs/native-runtimes) includes Node and npm. The [Blueprint](../render.yaml) selects Python and pins the tested toolchain.

| Setting | Value |
| --- | --- |
| Service | Web service, Python, Free, one instance |
| Verified hostname | zeroxtrace-demo.onrender.com |
| Source | Private 0xTRACE repository, main, repository root |
| Build | python scripts/build_hosted.py |
| Start | python -m backend.hosted |
| Health check | /healthz |
| PYTHON_VERSION | 3.15.1 |
| NODE_VERSION | 24.22.1 |
| TRACE_HOSTED_DEMO | 1 |
| Auto-deploy | Off |
| Storage | Temporary SQLite only |

The launcher takes no CLI arguments. It binds 0.0.0.0 on PORT, default 10000. Let Render supply PORT and RENDER_EXTERNAL_HOSTNAME. Keep the default onrender.com domain. No custom domains, preview services, environment groups, provider keys, secrets, disks or database URLs. Never point this service at the engineering checkout. Do not use the hosted command on a personal network.

## Node compatibility and retry

The original build compared the first Node executable on PATH with an exact version. The first failed deploy reached that comparison before npm installation. Its log did not identify the actual Node version. Keep the Blueprint settings unchanged.

The build prints sanitized system Python, Node and npm versions. It downloads the official Node 24.22.1 x64 archive into a temporary directory and verifies its pinned SHA-256 before extraction. It invokes the bundled npm CLI with that Node executable and prepends its binary directory for Vite and lifecycle scripts. The build needs outbound HTTPS to nodejs.org and the package registries. The hosted runtime still blocks application network connections.

For upgrades, review the [official checksums](https://nodejs.org/dist/v24.22.1/SHASUMS256.txt), update the version and platform digests together and repeat a clean build. Linux x64 and Windows x64 are supported. A missing download, digest mismatch or invalid toolchain stops the build.

For an existing service, open its Deploys page and choose Manual Deploy, then Clear build cache & deploy. Confirm the new main commit and the Build Node v24.22.1 line. Do not retry the failed commit or create another service. Leave auto-deploy off. See [manual deploys](https://render.com/docs/deploys).

## Provisioning reference for an approved rebuild

1. Open the [Render dashboard](https://dashboard.render.com/). In account settings under Git Deployment Credentials, add GitHub. Limit the Render GitHub App installation to the private 0xTRACE repository. [Git provider guide](https://render.com/docs/git-provider)
2. Choose New, then Blueprint. Connect the selected repository and main branch. Use render.yaml at the root. Review the plan before applying. It should create exactly one free web service. Alternatively choose New, Web Service and enter the table above manually. Use one path only.
3. Select the intended region. Review the commit, free plan, environment and health check. Applying the Blueprint or creating the service initiates deployment. Disabling automatic deploys does not prevent the first deployment.
4. Verify the build log reports the expected runtime versions and dashboard build. If a pinned runtime is unavailable, stop and retest the toolchain before changing it. Wait for a healthy service and use the HTTPS URL displayed by Render.
5. Confirm /healthz returns only status ok, /health reports demo and hosted, and the landing page displays the synthetic banner. Check all seven pages, synthetic report, deterministic Copilot and disabled reviews. Verify a cross-origin POST is rejected. Use only synthetic questions. Confirm no private data or live integrations appear. If the hostname changes, verify the replacement before updating links.
6. For rollback, suspend the service and inspect the failing revision. Deploy a reviewed known-good revision manually. Keep repository visibility unchanged.

## Isolation and constraints

- The app generates the synthetic database in a fresh temporary directory at startup. The clock for dashboard ranges stays anchored to the snapshot. A restart regenerates the snapshot. There is no saved visitor history.
- Only the landing page, bundle assets, status, catalog, dashboard, incident detail, timeline, report, analysis and Copilot routes are available. Read-only analysis and questions require the exact HTTPS Origin. A normal external link may open the landing document. The middleware ignores forwarded authority, scheme and client identity. See [health check Host behavior](https://render.com/docs/health-checks).
- Provider selection and collection never start. The process rejects live settings and local runtime files, and blocks outbound Python socket connections and subprocess launches after event-loop initialization. This is application-level protection. It cannot provide network isolation against arbitrary native code or a compromised host.
- One process shares 600 requests and 30 investigation calls per minute across visitors. The minimal readiness probe is separate. Copilot accepts at most 8192 bytes and a 500-character question. Avoid sensitive input. Render may retain infrastructure logs. Shared capacity can be exhausted by a busy visitor.
- The [Free plan](https://render.com/docs/free) spins down after 15 idle minutes and shares 750 monthly instance hours across the workspace. Expect cold starts and ephemeral storage. Review build and transfer quotas and [pricing](https://render.com/pricing) before use. No GPU or hosted model is required.
- Local launchers retain the original loopback checks and local review workflow. See [local setup](setup-guide.md). Run the offline suite and Chrome smoke tests there. The hosted Chrome flow simulates HTTPS over a temporary loopback listener and never contacts Render.
