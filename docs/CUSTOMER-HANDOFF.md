# VMware vCenter integration — customer handoff checklist

**Purpose:** Give this page to your customer's **VMware / virtualization / platform** team when scoping a Cisco Secure Workload (CSW) integration with VMware vCenter Server.

**Integration summary:** CSW connects to the vCenter **vSphere API (HTTPS)** to import **virtual machines** (hostname, IP, BIOS UUID) and **vCenter tags & categories** as CSW **labels**. It is **read-only** — CSW **never writes to vCenter** and does **not** enforce policy on vCenter. Enforcement happens on the VMs via the **CSW agent** (or Secure Firewall).

---

## Integration path

| Path | What CSW does | Credential needed | Data direction |
|---|---|---|---|
| **Labels & identity import** | Import VMs (hostname / IP / BIOS UUID) + tags/categories → `orchestrator_*` labels | **Read-only** vSphere role | CSW → vCenter (poll only) |

> There is **no enforcement mode** for vCenter. Deleting the orchestrator only **removes the labels** it provided (which can affect scopes/policies that reference them) — it changes nothing in vCenter.

---

## What we need from the VMware team

### 1. Service account

| Item | Detail |
|------|--------|
| **Account name** | e.g. `svc-csw@vsphere.local` (dedicated service account) |
| **vCenter version** | 6.5+ (current supported) with the vSphere API reachable |
| **Role** | Built-in **Read-only** |
| **Scope of permission** | Assigned at the **root** inventory object with **Propagate to children** enabled |
| **VMware Tools** | Installed/running on guest VMs (required for hostname/IP import) |

### 2. Connectivity

| Direction | Source | Destination | Port |
|-----------|--------|-------------|------|
| Outbound | CSW cluster / SaaS Secure Connector VM | vCenter FQDN / IP | **443/TCP** (HTTPS) |
| Outbound (SaaS) | Secure Connector VM | CSW SaaS FQDN | **443/TCP** |

**No inbound rules** to the Secure Connector VM are required.

### 3. Endpoint

Provide the **vCenter FQDN or IP** for the CSW **Hosts List**:

```
Example:
  vcenter-dc1.corp.example.com:443
```

- Point at the **vCenter Server**, not individual ESXi hosts.
- One external orchestrator in CSW = **one vCenter**.
- A second vCenter requires a **second** orchestrator.
- Prefer the **FQDN** so the certificate SAN matches (avoids self-signed / mismatch warnings).

### 4. Tag & category hygiene (this is the value)

- [ ] Confirm which **categories/tags** should become CSW labels (e.g. `Environment`, `Owner`, `Application`, `Tier`)
- [ ] Ensure those tags are **applied to the relevant VMs**
- [ ] Keep **category names** clean and consistent — they become the CSW **label keys** (`orchestrator_<CategoryName>`)
- [ ] Note: vCenter **custom attributes are NOT imported** — convert any needed ones to **tags**

---

## What CSW will produce

| vCenter source | CSW label | Example |
|----------------|-----------|---------|
| Orchestrator type | `orchestrator_system/orch_type` | `vcenter` |
| VM identity | inventory correlation | hostname / IP / BIOS UUID |
| Category + tag | `orchestrator_<CategoryName>` | `orchestrator_Environment=Production` |

Use these labels in **inventory search**, **scopes**, and **policy**. Because labels track the VM, policy follows the workload even when its IP changes.

---

## Security & compliance talking points

- **Read-only, one-way** — CSW polls vCenter over HTTPS and never writes to it.
- **Least privilege** — a dedicated **Read-only** account, propagated from the root; no admin rights required.
- **No enforcement on vCenter** — segmentation is enforced on the workloads (agents) / network (Secure Firewall), keeping the virtualization platform untouched.
- **Single source of truth** — your existing vCenter tags become the policy vocabulary; no duplicate metadata to maintain.
- **Dedicated service account** — auditable, rotatable credentials; stored encrypted in CSW.

---

## Validation (joint test)

| # | Test | Owner | Pass |
|---|------|-------|------|
| 1 | vSphere API login with service account from CSW / Secure Connector | VMware + CSW team | ☐ |
| 2 | Orchestrator **Connection Status: Success** | CSW admin | ☐ |
| 3 | VMs visible in inventory (`orchestrator_system/orch_type = vcenter`) | CSW admin | ☐ |
| 4 | vCenter tag appears as label (`orchestrator_<Category> = <Tag>`) | Security architect | ☐ |
| 5 | Change a tag in vCenter → label updates in CSW after delta/full interval | VMware + CSW team | ☐ |

---

## References

- Full guide: [CSW-vCenter-Integration-Guide.md](../CSW-vCenter-Integration-Guide.md)
- Cisco official: [External Orchestrators — VMware vCenter](https://www.cisco.com/c/en/us/td/docs/security/workload_security/secure_workload/user-guide/4_0/cisco-secure-workload-user-guide-on-prem-v40/configure-external-orchestrators-in-secure-workload.html)
- Integration requirements: [Secure Workload integration requirements](https://www.cisco.com/go/secure-workload/requirements/integrations)
- Compatibility Matrix: [Secure Workload](https://www.cisco.com/c/m/en_us/products/security/secure-workload-compatibility-matrix.html)

---

*Generic template — no customer-specific names. Customize contacts and endpoints locally before sending.*
