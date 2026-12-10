# portable-agent-repository-kit detailed threat-model baseline

## Status and scope

Source baseline: `bfc41923fb497b495e95dc7dee644313b51b368b`. Adoption: 2026-10-08.
Status: source-based initial model; qualified human security review pending.
This model contains attack hypotheses, not validated vulnerability findings.
Existing canonical security documentation and stricter acceptance gates remain
applicable. Future changes must update this baseline rather than treating its
source revision as evidence for newer behavior.

PARK copies and configures a repository template, synchronizes agent adapters and provides validation/workboard workflows. Generated projects have their own architecture and must not inherit PARK-specific threat conclusions. Template generation does not deploy or establish runtime security.

## Assets, actors and assumptions

Assets: User destination files; source template and instruction integrity; private local config/audit reports; project identity/license metadata; generated skills and CI; workboard state and Git history; review decisions, protected-branch settings, and exact-head check integrity.

Actors: Template consumer; malicious template/skill contributor; local actor changing filesystem paths; compromised copied dependency or action; agent misinterpreting generated guidance; PR author, designated reviewer, compromised maintainer account, and workflow with check-writing authority.

Assume an authorized operator, a trusted host and reviewed checkout. Treat input,
remote responses and imported content as untrusted. Repository access or a local
host administrator can bypass controls inside that same authority domain. Live
IAM, network controls, secret backend behavior and release protection require
operating evidence; they are not inferred from configuration files. Credentials,
private payloads and real identifiers must never be copied into this document.

## Components, data flows and trust boundaries

| Flow | Boundary and effective authority |
| --- | --- |
| Source template → copy → destination | Source content becomes a new trusted development surface; destination must be empty and outside source. |
| Project parameters → token rendering / license → generated repository | Identity substitution is limited to the generated project documents and review configuration. |
| Canonical skills → Claude/other adapters → agent runtime | Copied instructions are capabilities, not merely prose. |
| Generated repo → future project code / deployment | The future project owner must replace pending architecture and review scope with evidence. |
| PR/review events → GitHub API → trusted default-branch gate → exact-head check | Untrusted event data only selects a live lookup; the gate has read access plus check-writing authority and must not execute PR content. |

```mermaid
flowchart LR
  O[Operator parameters] --> G[Template generator]
  T[Reviewed source template] --> G
  G --> D[Empty external destination]
  D --> A[Canonical skills and generated adapters]
  D --> S[Pending project-specific security scaffolds]
  A --> R[Future agent runtime]
  R --> W[Local workboard and Git history]
  P[PR and review events] --> N[Read-only notification]
  N --> C[Trusted default-branch review gate]
  H[Live GitHub API state] --> C
  C --> X[Exact-head check]
```

The flow table defines the project-specific boundaries behind this overview.
Authentication of an upstream service does not make its content trusted. Review
the effective filesystem path, subprocess arguments, network recipient, cloud
account and credential recipient rather than only their user-supplied labels.

## Implementation evidence inventory

- `scripts/_template_common.py`: inspect at the baseline revision; evidence scope is limited to this component.
- `scripts/create_project.py`: inspect at the baseline revision; evidence scope is limited to this component.
- `scripts/agent/sync_adapters.py`: inspect at the baseline revision; evidence scope is limited to this component.
- `tests/test_template.py`: inspect at the baseline revision; evidence scope is limited to this component.
- `docs/SECURITY_MODEL.md`: inspect at the baseline revision; evidence scope is limited to this component.
- `.agents/skills/clear-writing/` and its generated adapter: portable writing
  instructions and original attributed guidance; no added command, network or
  credential authority. Contract and generation tests check resource presence,
  not prose quality or actual agent invocation. T03 still applies to instruction
  integrity; human review remains pending.
- `scripts/agent/check_code_documentation.py`, its policy/baseline and behavioral
  tests: offline AST inspection adds a read-only source/configuration boundary.
  The checker rejects malformed schemas, duplicate JSON keys, unsafe relative
  paths, unregistered source symlinks, oversized inputs and parse errors. Registered
  directory aliases must resolve to exact in-root canonical directories that remain
  checked; excluded or chained targets are rejected. It does not execute inspected
  code or print source bodies, including through Python parser warnings. Tests cover
  those negative boundaries,
  unchanged versus changed legacy content, and generated repositories without Git.
  A local actor racing filesystem checks remains outside the trusted stable
  workspace assumption; the checks are not a sandbox or concurrent filesystem
  security primitive. Baseline/policy changes can weaken coverage and require
  review. Structural success does not establish prose accuracy or other-language
  coverage. No network, credential or deployment authority is added.
- `.github/review-policy.json`, `.github/workflows/owner-review-gate.yml`,
  `.github/workflows/review-event-notification.yml`, and
  `scripts/ci/review_gate.py`: owner-review trust boundary introduced after the
  baseline; tests are implementation evidence, not hosted-enforcement evidence.

## Threat register and prioritization

Impact High means private-data/credential exposure, authority escalation, material
integrity loss or substantial operational harm. Medium means bounded disclosure,
misleading results or recoverable disruption. Likelihood Medium means an exposed
or routinely supplied input could reach the boundary; Low needs stronger local
access or multiple prerequisites. P1 requires review/remediation or explicit human
risk acceptance before the affected capability is released; P2 requires scheduled
hardening and validation before expanding exposure. These are qualitative planning
priorities, not CVSS scores or proof of exploitability.

For every entry below, the human accountable owner is **maintainer/security
reviewer, assignment pending**. Triage within 30 days of adoption; complete P1
validation before the affected release/capability expansion and schedule P2 within
90 days. Existing controls do not close the hypothesis without validation.

### T01: Destination overwrite

- Attack path / prerequisite: Generation destroys existing user work or recursively copies source into itself.
- Inherent impact: High; likelihood: Low; priority: P2.
- Existing evidence / limitation: _template_common.py rejects nonempty destinations and destinations inside source.
- Proposed mitigation and validation: Run destination preservation and recursive-path regression tests; consider concurrent filesystem mutation outside current guarantee.
- Residual risk / status: unverified; human review and evidence pending. Retain
  this entry until a reviewer records outcome, exact revision and remaining risk.

### T02: Private-file propagation

- Attack path / prerequisite: Local configuration or audit output is copied into a public generated project.
- Inherent impact: High; likelihood: Medium; priority: P1.
- Existing evidence / limitation: Copy/synchronization excludes *.local.json and churn-v* reports plus known runtime files.
- The generator copies only tracked regular files from a Git checkout. Regression tests cover untracked private files, tracked links outside the source and rejection of extracted directories that lack a Git inventory.
- Residual risk / status: unverified; human review and evidence pending. Retain
  this entry until a reviewer records outcome, exact revision and remaining risk.

### T03: Canonical instruction compromise

- Attack path / prerequisite: Malicious template/skill changes grant agents dangerous capabilities in every generated project.
- Inherent impact: High; likelihood: Medium; priority: P1.
- Existing evidence / limitation: Adapter drift checks demonstrate consistency only; synchronized malicious instructions remain malicious.
- Proposed mitigation and validation: Apply the configured owner-review policy,
  require qualified human review where claimed, and inspect effective permissions
  in generated output. Owner-account authorship alone is not manual-review evidence.
- Residual risk / status: unverified; human review and evidence pending. Retain
  this entry until a reviewer records outcome, exact revision and remaining risk.

### T04: Template-model inheritance

- Attack path / prerequisite: A generated app claims PARK-specific controls or retroactive human review.
- Inherent impact: High; likelihood: Medium; priority: P1.
- Existing evidence / limitation: This change introduces project-specific pending model and review scaffolds during configuration.
- Proposed mitigation and validation: Regression-test replacement of source model and coverage; require architecture inventory before first behavior change/release.
- Residual risk / status: unverified; human review and evidence pending. Retain
  this entry until a reviewer records outcome, exact revision and remaining risk.

### T05: Parameter/rendering confusion

- Attack path / prerequisite: Project identity substitutions unintentionally alter executable text or unsafe paths.
- Inherent impact: Medium; likelihood: Medium; priority: P2.
- Existing evidence / limitation: Slug, owner and default-branch validation exists; token replacement visits text files.
- Proposed mitigation and validation: Test invalid inputs and generated contract; review new token-bearing executable formats before adding them.
- Residual risk / status: unverified; human review and evidence pending. Retain
  this entry until a reviewer records outcome, exact revision and remaining risk.

### T06: Dependency/release compromise

- Attack path / prerequisite: Copied workflow or dependency fetch executes untrusted supply-chain content.
- Inherent impact: High; likelihood: Medium; priority: P1.
- Existing evidence / limitation: Local contract and adapter checks exist; they are not a provenance proof.
- Scanner maintenance: the pre-push policy requires upstream stable-release
  verification before pushing, reviewed pin/test/doc updates and trusted-gate
  refresh. The optional gate pins Semgrep 1.187.0 and Trivy 0.76.2; no rule,
  severity threshold, bypass or token permission changes accompany this refresh.
  Release recency is not evidence that a tool or transitive dependency is secure.
- Dependency refresh (2026-11-23): optional validation uses Ruff 0.17.6 and
  Coverage 7.17.5 (Python >=3.11); Build 1.6.1 and pip-audit 2.10.1 remain current.
  Workflow actions are pinned to verified release commits for checkout v7.0.1
  and setup-python v7.1.0, reducing mutable-tag exposure without changing token
  permissions. Vulnerability scans describe known findings at scan time, not a
  guarantee of vulnerability-free dependencies or upstream action bundles.
- AAIF catalog alignment (2026-11-23): instructions now identify `AGENTS.md`,
  Agent Skills, and MCP as distinct projects in the AAIF catalog. This is
  documentation-only: it adds no parser, command, permission, network recipient,
  or client-support claim.
- The November 20 scanner update triggered reassessment. The previous owner decision covers the historical configuration described below.
- Native scanner remediation (2026-11-20): the supported Semgrep setup uses an
  offline standard-library installer with three pinned official wheel SHA256
  identities (macOS ARM64 and Linux glibc >=2.34 ARM64/x86_64). It verifies bytes
  before ZIP parsing, rejects unsafe entries, extracts only the native engine
  and its linked bundled library closure, checks the raw exact version, and
  refuses existing destinations. The gate requires the native `osemgrep` and
  `semgrep-core` names to identify the same file; it uses experimental native
  scanning and validates stdout JSON without a Python fallback. MCP,
  OpenTelemetry API and wcmatch are neither installed nor loaded by this setup,
  removing the source of all eight Python scanner-environment advisories.
  Existing venvs are unchanged and retain their findings until separately retired.
  Scanner rules, Trivy checks, audits and suppression protections remain enabled;
  the relative native ignore basename and its case-folded aliases are reserved
  in every path component throughout the committed tree, including on
  case-insensitive macOS filesystems.
- Native residual boundary: hashes identify supplied release bytes, not publisher
  trust or absence of vulnerabilities in the engine or bundled/system libraries.
  Native execution was verified on macOS ARM64 and emulated Linux x86_64. Linux ARM64 has extraction coverage only. Trusted PATH, local tools and
  installation directories remain required. Unsupported hosts fail closed;
  no container or Python fallback is qualified. See the current boundary and
  retained [historical assessment](security/SCANNER_REACHABILITY.md).
- Previously accepted scoped risk: a separate audit of Semgrep 1.183.0's Python environment found
  five medium-severity CVEs in its constrained MCP and OpenTelemetry dependencies.
  Source tracing, independent automated review and a real instrumented scan found
  the affected paths unreachable in this gate's local-scan mode. The owner
  explicitly approved the [bounded acceptance](security/SCANNER_REACHABILITY.md)
  on 2026-11-04, expiring 2026-12-04 or on a relevant tool/configuration change.
  The maintainer owns reassessment/remediation; the reviewed executable/fallback
  installation, fixed argv and sanitized environment are required. Other modes
  and hostile local state are excluded. No vulnerability-free claim, CVE
  suppression, incompatible override or independent human code review is implied.
- Proposed mitigation and validation: Inventory actions and downloaded tools; pin/review sources, restrict token permissions and verify release provenance.
- Residual risk / status: unverified; human review and evidence pending. Retain
  this entry until a reviewer records outcome, exact revision and remaining risk.

### T07: Build or dependency compromise

- Attack path / prerequisite: A compromised dependency, image or workflow obtains developer or release authority.
- Inherent impact: High; likelihood: Medium; priority: P1.
- Existing evidence / limitation: Repository validation is evidence of local checks, not proof of dependency provenance or hosted policy.
- Proposed mitigation and validation: Inventory and pin applicable dependencies/actions/images; review changes, scan known issues and verify exact release artifact provenance.
- Residual risk / status: unverified; human review and evidence pending. Retain
  this entry until a reviewer records outcome, exact revision and remaining risk.

### T08: Incident recovery failure

- Attack path / prerequisite: Credentials, data or service availability cannot be recovered after compromise or accidental change.
- Inherent impact: High; likelihood: Low; priority: P2.
- Existing evidence / limitation: Operational checkpoints preserve code history; data and credential recovery require separate procedures.
- Proposed mitigation and validation: Human owner must document detection signals, restricted incident evidence, credential revocation, backups and a disposable restore exercise.
- Residual risk / status: unverified; human review and evidence pending. Retain
  this entry until a reviewer records outcome, exact revision and remaining risk.

### T09: Review-gate spoofing, stale state, or privileged execution

- Attack path / prerequisite: A malicious PR influences a privileged job; an
  unauthorized, bot, same-author, stale, dismissed, or changed review is accepted;
  a check with the expected name is spoofed; or review/head state changes during
  evaluation.
- Inherent impact: High; likelihood: Medium; priority: P1.
- Existing evidence / limitation: The default-branch gate uses a strict
  repository-bound policy and live paginated API reads, validates account types and
  collaborator permission, resolves each designated reviewer's latest decisive
  review, checks the head again, and never checks out PR code or downloads its
  artifacts/cache. Before fallible live authorization reads, a workflow-run event
  creates a fresh in-progress check on its associated head; the event locates that
  pessimistic check but never authorizes success. The review notifier has no
  repository permissions. Tests cover malformed policy, workflow identity and PR
  association, stale/dismissed/unauthorized/bot/same-author approvals, pre-check
  API failure, pagination parsing, and a head race. The check workflow still has
  `checks: write`, depends on GitHub Actions and `actions/checkout`, and source files
  do not prove hosted protection.
- Proposed mitigation and validation: After trusted code reaches the default
  branch, activate and read back the protections in
  `docs/OWNER_REVIEW_POLICY.md`; require `validate` and `Owner review gate`, bind
  their source app where supported, cover administrators, keep bypass actors empty,
  and verify review edits/dismissals retrigger. Re-evaluate workflow/action
  provenance at each change.
- Residual risk / status: A review can change after the last API read and before a
  merge; event delivery and startup precede the pessimistic refresh, and malformed
  or ambiguous association needs manual dispatch. Notification and manual dispatch
  reduce but do not eliminate those windows. Another trusted check writer can
  imitate an unbound check name, and a compromised maintainer or default-branch
  workflow remains authoritative. Qualified human review and hosted activation
  evidence are pending; no risk is accepted here.

## STRIDE and privacy coverage

| Category | Review obligation |
| --- | --- |
| Spoofing | Verify user/service/endpoint identity and binding to effective resource; reject stale/replayed authorization. |
| Tampering | Protect source, state, imported records and generated artifacts; test races and malformed input. |
| Repudiation | Record bounded, redacted action and review evidence with revision and actor; protect audit access. |
| Information disclosure | Trace secrets/private data through storage, logs, exports, backups and external recipients. |
| Denial of service | Bound input size, concurrency, retries and time; test dependency failure and recovery. |
| Elevation of privilege | Inventory tool/subprocess, filesystem, cloud and release privileges; deny unauthorized capability expansion. |
| Privacy | Confirm purpose, consent, minimization, retention/deletion and provider handling before real private data use. |

These obligations apply to each flow above. A component without a given surface
must record why the control is inapplicable; absence of evidence is not a pass.

## Security operations and open questions

Before real deployment or expanded capability, assign named human owners and
confirm effective identity/IAM, endpoint and network exposure, secret storage and
rotation, private-data lifecycle, dependency provenance, release authority and
resource limits. Record deployment/version-specific evidence and unresolved gaps.
Define redacted detection signals for rejected authorization, unexpected endpoint
changes, repeated parse failures and resource exhaustion where applicable. Keep
incident evidence access restricted. Document credential revocation, containment,
recovery owner, backups and restore validation; do not execute live destructive
or paid operations without their existing authorization.

Validate threats with synthetic negative tests and bounded local fixtures first;
use authorized integration/live checks only where needed and identify their
actual operating scope. A passing static/local test does not establish hosted,
packaged, cloud or physical-device assurance. Security findings discovered during
validation need reproducible evidence and separate tracked remediation.

## Maintenance and human acceptance

Update this model alongside changes to any listed asset, flow, recipient,
permission, parser, dependency, build or deployment assumption. Review at each
release and quarterly; record next review date when a human accepts the baseline.
Use [Engineering review policy](ENGINEERING_REVIEW.md) for reference frameworks,
checkpoint commits and exact-revision approval, and
[Review coverage](security/REVIEW_COVERAGE.md) for the outstanding retroactive
inventory. Human reviewer/date/accepted revision: **pending**. No residual risk is
accepted by this initial document.

## Optional Goblin Council boundary (2026-10-18)

Scope: `extensions/goblin-council/**` and its integration in PARK validation and
project generation. Assets include the primary HEAD/index/files, candidate
patches, local Codex configuration, model credentials, and private run journals.
The operator installs trusted skills; untrusted task/code/model output enters
separate CLI writer and reviewer sessions; a local coordinator owns promotion.
The installer only registers owned symlinks and refuses collisions. Generation
carries the package without activating it or extending other vendors’ adapters.

- **G01, P1, high impact / medium likelihood:** discarded drafts or malicious
  candidate instructions mutate the primary checkout. Private-index snapshots,
  separate writer/reviewer sandboxes and native negative write probes constrain
  mutations. Tests exercise dirty tracked/untracked/index preservation and
  rejection. Native enforcement must also be verified on each supported host.
- **G02, P1, high impact / medium likelihood:** stale reviews or concurrent edits
  cause unreviewed promotion. Candidate-bound reports, immutable review trees,
  isolated validation, binary patch integrity, and primary fingerprints gate
  promotion. Tests cover stale reports, tampering and concurrent primary edits.
  The cooperative lock cannot prevent a human editor racing a multi-file apply;
  interrupted promotion requires inspection, never automatic destructive reset.
- **G03, P1, high impact / medium likelihood:** model/tool access exposes private
  data or widens authority. Stage tools disable network, MCP, plugins and nested
  delegation; model requests still send task/code context to the configured
  provider. Read-only is not a confidentiality boundary. Trusted host hooks and
  user policy remain authoritative. Journals contain private code and must not
  be published. Provider/account access is separate from deterministic tests.
- **G04, P2, medium impact / low likelihood:** installer overwrite or broad cleanup
  destroys another installation/run. All links are preflighted for ownership;
  cleanup is run-specific, and interrupted promotion cannot be abandoned. Tests
  cover collision refusal, idempotence and partial install rollback. Installation
  assumes a trusted destination without hostile concurrent filesystem mutation.

Evidence: extension tests, native opt-in probe, and
[verification guide](../extensions/goblin-council/docs/verification.md). The
implementation originated in the maintainer’s standalone Goblin Council package;
no model SDK or third-party proxy is bundled. Human owner: maintainer/security
reviewer assignment pending. Validate P1 controls before affected release;
residual risk acceptance and exact-revision human review remain pending.

### Project bootstrap

Setup consumes local project metadata and pinned integration assets. Local creation stages output before publication. In-place initialization requires a fresh checkout and rejects symlinks or existing integration state. The initial coordinator has no network or release authority. Profile edits affect generated project obligations and require policy review.

### Project assurance and release provenance

Project authors control pull request contents, including their proposed policies and tests. PR scanners use read-only repository access on hosted runners. Trusted branch protection and qualified review of workflow and policy changes are deployment prerequisites. Exact-commit tests can still have weak assertions. Review the requested outcome and exercise the real entry point. Scan findings and SBOMs can contain sensitive metadata, so restrict evidence access.

The assurance job checks a committed CycloneDX source inventory against hashes of
recognized tracked dependency manifests and also publishes a fresh Trivy scan.
A contributor can alter the inventory, its recorded hashes, or the checker in a
PR, and the freshness check does not prove that components are complete or match
the manifests. Review these changes alongside dependency changes; protect the
required assurance workflow and its policy through the existing review controls.
Unresolved transitive dependencies, unrecognized manifests, downloaded tools and
built artifacts can be absent from the source inventory. Scanner failure blocks
assurance, and scanner output must be handled as potentially sensitive metadata.
Qualified human review of this additional evidence remains pending.

Topic-branch pushes compare the scanned head with its merge base on the default branch. This keeps earlier commits in scope when a later push reruns the handoff's acceptance checks.

The release workflow signs the source archive on a manual default-branch run. Only the attestation job receives OIDC and attestation write permissions. Critical releases check environment protection and require reviewed recovery evidence. Repository administrators own branch rules, designated reviewer configuration, environment protection and mapping product build outputs to signed subjects. Live enforcement and independent human review require evidence from the deployed repository.

Scanner provisioning trusts GitHub release metadata for Gitleaks and Trivy and PyPI for Semgrep. The installer selects the platform asset by name and verifies its advertised SHA-256 before extraction. The publisher or release service could replace both the asset and digest. A new stable release can change scanner behavior, and an outage can block validation. The maintainer owns investigation of these failures. The read-only hosted assurance job exercises the concrete tools and records their versions. The local validation environment resolves pip-audit through its Python package index. A lower bound of 2.10.1 excludes the obsolete 2.6.1 dependency graph observed in hosted scanning and allows future releases. Qualified human review of these trust assumptions is pending.
