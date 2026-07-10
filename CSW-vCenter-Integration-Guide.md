# Cisco Secure Workload → VMware vCenter Integration Guide

![Visitors](https://visitor-badge.laobi.icu/badge?page_id=chandrapati.csw-vcenter-integration.guide&left_text=visitors)

A step-by-step, **beginner-friendly** guide to integrating **VMware vCenter Server** with **Cisco Secure Workload (CSW)** using the **External Orchestrator (`type: VMware vCenter`, `orch_type: vcenter`)**.

CSW connects to the vCenter **vSphere API** to:
1. **Import virtual machines and hosts** as inventory context — **hostname, IP, BIOS UUID**.
2. **Import vCenter tags and categories** as CSW **labels** (`orchestrator_<CategoryName>=<TagValue>`, `orchestrator_*`).

> **⚠ Disclaimer:** This is a **community reference guide** prepared by Cisco Solutions Engineering — not an official Cisco product document. Always refer to the [official Cisco Secure Workload documentation](https://www.cisco.com/c/en/us/support/security/tetration/series.html) and the [Compatibility / Integration Requirements Matrix](https://www.cisco.com/c/m/en_us/products/security/secure-workload-compatibility-matrix.html) for authoritative, up-to-date guidance.

---

## 0. New to CSW or vCenter? Read this first (2 minutes)

- **Cisco Secure Workload (CSW)** discovers how applications talk and builds **least-privilege micro-segmentation** using **labels → scopes → policies**.
- **VMware vCenter Server** is the management plane for a **vSphere / ESXi** estate. It knows every **virtual machine**, which **ESXi host / cluster / datacenter** it runs on, and any **tags & categories** your platform team applies (e.g. `Environment: Production`, `Owner: Payments`, `Tier: Web`).

**Why integrate them?**

| Problem without the integration | What the integration gives you |
|---|---|
| CSW sees IP addresses, not "which VM / which business context" | The **orchestrator** imports each VM's **hostname, IP, BIOS UUID** and stamps CSW inventory with that identity |
| Your team already curates rich metadata in vCenter tags | Those **vCenter tags/categories become CSW labels** — write scopes and policy in business terms (`orchestrator_Environment=Production`) instead of maintaining a second source of truth |

> **Important scope note:** vCenter is a **label-import orchestrator only**. CSW **does not push enforcement to vCenter**. Segmentation is enforced **on the VMs themselves via CSW agents** (or on the network via Secure Firewall). Think of vCenter as a **source of truth for labels**, not an enforcement point.

---

## 1. Architecture

![CSW and VMware vCenter Integration Architecture](csw-vcenter-architecture.png)

*The External Orchestrator uses the vCenter vSphere API (HTTPS) to import VM inventory, tags, and categories as labels. There is no enforcement path back to vCenter — CSW enforces on the workloads via agents.*

| Path | Direction | Transport | Purpose |
|---|---|---|---|
| **External Orchestrator** | CSW → vCenter | HTTPS vSphere API (TCP/443) | Import VMs (hostname, IP, BIOS UUID) + tags/categories → labels |

---

## 2. What you get

**Inventory identity** — CSW correlates each vCenter VM to inventory by **BIOS UUID / hostname / IP**, so a workload is recognizable as a named VM instead of a bare address.

**Labels from vCenter tags & categories** — every vCenter **category/tag** applied to a VM becomes a searchable CSW label:

| Key | Value |
|---|---|
| `orchestrator_system/orch_type` | `vcenter` |
| `orchestrator_system/name` | *(name you gave the orchestrator)* |
| `orchestrator_system/cluster_id` / `cluster_name` | *(orchestrator identity)* |
| `orchestrator_<CategoryName>` | *(the tag value in that category, e.g. `orchestrator_Environment=Production`)* |

Use these in **inventory search**, **scopes**, and **policies** — for example, build a scope for everything tagged `Environment: Production` in vCenter, or write a policy that only matches VMs whose `orchestrator_Tier=Web`.

> **What this does *not* do:** No flow visibility, no enforcement to vCenter, and **vCenter "custom attributes" are not imported** — only **tags and categories** are (see §8).

---

## 3. Prerequisites

### VMware vCenter side
- **vCenter Server 6.5+** (use a current, supported release) with the **vSphere API** reachable over **HTTPS/443**.
- A vCenter account for CSW with **Read-only** role, applied at the top of the inventory hierarchy with **Propagate to children** enabled.
- **VMware Tools** installed and running on the guest VMs — required for reliable **hostname / IP** import.
- The **tags and categories** you want CSW to consume should already be applied to the relevant VMs.

### Cisco Secure Workload side
- CSW **4.x** (on-prem or SaaS). Orchestrators live under **Manage → Workloads → External Orchestrators**.
- A user with **Site Admin / Root Scope Owner** rights, or an API key with the `external_integration` capability for the API path (§7).
- For **SaaS / non-routable vCenter**: a healthy **Secure Connector** tunnel (§4.1).

### Network / firewall
- **HTTPS (TCP/443)** from the CSW source (cluster / SaaS egress / Secure Connector VM) **→ vCenter FQDN / IP**.

### 3.1 Create a least-privilege vCenter service account (recommended)

1. In vCenter: **Administration → Single Sign On → Users and Groups → Add** a dedicated user (e.g. `svc-csw@vsphere.local`) with a strong, unique password.
2. **Administration → Access Control → Global Permissions → Add**.
3. Assign the user the built-in **Read-only** role.
4. Select the **root** object (vCenter / top of inventory) and check **Propagate to children** so all datacenters, clusters, hosts, and VMs are visible.

> **Security:** Store this credential in your secrets manager. Never commit it to source control. CSW stores it encrypted; you must **re-enter the password every time you edit** the orchestrator. Read-only is sufficient — vCenter integration never writes to vCenter.

---

## 4. Configure the vCenter External Orchestrator (UI)

**Path:** `Manage → Workloads → External Orchestrators → Create New Configuration`

### Step 1 — Basic tab

Select **Type = VMware vCenter**, then fill the common fields:

| Field | Required | Value / guidance |
|---|---|---|
| **Name** | ✅ | Unique per tenant, e.g. `vcenter-dc1` |
| **Type** | ✅ | `VMware vCenter` (not editable after creation) |
| **Description** | ❌ | e.g. "DC1 vCenter — VM identity + tag/category labels" |
| **Username** | ✅ | The vCenter service account (e.g. `svc-csw@vsphere.local`) |
| **Password** | ✅ | The service account password (re-enter on every edit) |
| **Full Snapshot Interval (s)** | ✅ | How often to re-poll the full vCenter inventory |
| **Delta Interval (s)** | ❌ | Incremental poll. **Cisco recommends ≥ 600s (10 min)** to reduce vCenter load |
| **Accept Self-signed Cert** | ❌ | Check only if vCenter presents a self-signed cert (lab). Prefer a CA-signed cert in production |
| **Secure Connector Tunnel** | ❌ | Check for **SaaS / non-routable** vCenter (see §4.1) |

### Step 2 — Hosts List tab

Add the vCenter endpoint:

| Column | Value |
|---|---|
| **Host Name / IP** | vCenter **FQDN** or IP |
| **Port** | `443` |

- Point at the **vCenter Server** (which manages the ESXi hosts) — **not** individual ESXi hosts.
- A **separate vCenter** requires a **separate orchestrator**.
- Prefer the **FQDN** so the presented certificate's SAN matches (avoids the need to accept self-signed / mismatched certs).

### Step 3 — (Optional) Alerts tab
- Check **Alert enabled**; set **Severity** and **Disconnect Duration (m)**.
- Also enable **Connector Alerts** under **Manage → Workloads → Alert Configs**.

### Step 4 — Create
Click **Create**. Allow ~1 minute for the connection status to update. The first full snapshot of the inventory completes asynchronously (larger estates take longer).

### 4.1 (SaaS only) Secure Connector tunnel

Skip if CSW is **on-prem** and can reach vCenter directly. For **SaaS/TaaS** or a non-routable vCenter:

1. In CSW: **Manage → Workloads → Secure Connector** → download/register the client on a Linux VM that **can** reach vCenter.
2. Size per the [Compatibility Matrix](https://www.cisco.com/c/m/en_us/products/security/secure-workload-compatibility-matrix.html) (2 vCPU / 4 GB RAM; RHEL/Rocky/Alma).
3. Confirm the Secure Connector is **Active/Connected**, then check **Secure Connector Tunnel** on the orchestrator.

---

## 5. Verify label import

### 5.1 Connection status
Open the orchestrator row — the **Connection Status** should reach **Success**. If it isn't, click the row and read the error (bad credentials, unreachable host, or cert error).

### 5.2 Find your vCenter VMs in inventory
**Path:** `Investigate → Inventory Search`

```
orchestrator_system/orch_type = vcenter
```

```
orchestrator_Environment = Production
```

Each VM appears with its vCenter-derived labels. Confirm the **category → label** mapping matches what you see in vCenter (**Menu → Tags & Custom Attributes → Categories**).

> **Tip:** vCenter **category names** become the **label key** (prefixed `orchestrator_`), and the **tag value** becomes the **label value**. Keep category names clean and consistent — they become your policy vocabulary.

---

## 6. Build scopes and policy from vCenter labels

vCenter is **label-only**, so the value shows up in how you **organize and enforce** in CSW:

1. **Scopes** — create a scope tree from vCenter context, e.g. `orchestrator_Environment = Production` and child scopes by `orchestrator_Tier` (Web/App/DB) or `orchestrator_Owner`.
2. **Inventory filters** — reusable queries (`orchestrator_Application = payments`) that feed workspaces.
3. **Policy** — write rules in business terms; because labels track the VM, policy **follows the workload** even as its IP changes.
4. **Enforcement** — happens on the VM via the **CSW agent** (or via Secure Firewall / cloud security groups) — **not** through vCenter. Roll out in monitor → enforce stages as usual.

> **Keep vCenter tags authoritative:** because CSW re-imports on each interval, changing a tag in vCenter re-labels the workload in CSW automatically (after the delta/full interval), so scopes and policy stay aligned with your platform team's source of truth.

---

## 7. (Alternative) Configure the orchestrator via OpenAPI

For automation. The API key needs the `external_integration` capability.

`POST /openapi/v1/orchestrator/{rootScopeName}`

```python
import os, json

req_payload = {
    "name": "vcenter-dc1",
    "type": "vcenter",
    "description": "DC1 vCenter - VM identity + tag/category labels",
    "hosts_list": [
        {"host_name": "vcenter-dc1.corp.example.com", "port_number": 443}
    ],
    "username": "svc-csw@vsphere.local",
    # Pull the secret from env / a secrets manager - never hardcode credentials
    "password": os.environ["VCENTER_CSW_PASSWORD"],
    "full_snapshot_interval": 3600,
    "delta_interval": 600,          # >= 600s (10 min) recommended for vCenter
    "insecure": False,              # True only to accept self-signed certs (lab)
    "use_secureconnector_tunnel": False   # True for SaaS / non-routable vCenter
}

resp = restclient.post("/orchestrator/Default", json_body=json.dumps(req_payload))
print(resp.status_code, resp.text)
```

> **Security note (applied per repo policy):** the sample reads the password from an environment variable (`os.environ`) rather than embedding it. Never commit credentials or API keys; store them in a secrets manager and inject at runtime.

Useful endpoints: `GET/POST/PUT/DELETE /openapi/v1/orchestrator/{scope}[/{id}]`.

---

## 8. Caveats & troubleshooting

| Symptom / topic | Guidance |
|---|---|
| **Connectivity / auth failure** | Allow HTTPS from the CSW source (cluster / SaaS egress / Secure Connector VM) → vCenter FQDN. Verify credentials and that the account has **Read-only + Propagate to children** at the root. |
| **Certificate error** | vCenter presents a self-signed / mismatched cert → install a CA-signed cert and use the **FQDN** (preferred), or check **Accept Self-signed Cert** / set `insecure: True` (lab only). |
| **VM has no hostname / IP** | Install and start **VMware Tools** on the guest — hostname/IP import depends on it. |
| **Custom attribute missing as a label** | Expected — vCenter **custom attributes are not imported**. Only **tags and categories** become labels. Convert the needed custom attributes to tags. |
| **Label not updating after a tag change** | vCenter changes appear after at least the configured **delta interval** (≥ 10 min recommended) or the next full snapshot. |
| **No enforcement happening on vCenter** | Expected — vCenter is **label-only**. Enforce on the VMs via the **CSW agent** (or Secure Firewall). |
| **High vCenter load / API pressure** | Increase the **delta interval**; use a dedicated read-only account; point at vCenter (not ESXi hosts). |
| **Duplicate / stale VMs** | Powered-off or removed VMs age out on the next full snapshot; confirm the orchestrator is polling successfully. |

---

## 9. Video references

> **There is currently no dedicated Cisco Secure Workload + vCenter video** in the Cisco/community catalog. The videos below cover the **same external-orchestrator + label-import pattern** and general CSW concepts — useful analogs while configuring vCenter.

| Video | Why it's relevant |
|---|---|
| [Connector Overview](https://youtu.be/H6QxuouzeC8) | What connectors/orchestrators do and how they enrich telemetry with context |
| [Cisco Secure Workload: Labels](https://www.youtube.com/watch?v=NLoZq0wiTU8) | How imported labels (like vCenter tags) drive policy |
| [Cisco Secure Workload: Scopes](https://www.youtube.com/watch?v=3KBmanCNm4U) | Turn vCenter-derived labels into a scope tree |
| [DNS Server Integration](https://www.youtube.com/watch?v=hD0WpBRLCiM) | Another label-only external orchestrator (same UI pattern) |
| [CSW-User-Education video library](https://github.com/chandrapati/CSW-User-Education) | Full curated CSW learning path (scopes, labels, policy, enforcement) |

> *Tetration* is the former product name for Cisco Secure Workload — the concepts apply directly. If Cisco publishes a vCenter-specific demo, this section will be updated.

---

## 10. References

- [CSW — External Orchestrators, incl. VMware vCenter (On-Prem 4.0)](https://www.cisco.com/c/en/us/td/docs/security/workload_security/secure_workload/user-guide/4_0/cisco-secure-workload-user-guide-on-prem-v40/configure-external-orchestrators-in-secure-workload.html)
- [CSW — External Orchestrators (SaaS 4.0)](https://www.cisco.com/c/en/us/td/docs/security/workload_security/secure_workload/user-guide/4_0/cisco-secure-workload-user-guide-saas-v40/configure-external-orchestrators-in-secure-workload.html)
- [CSW — OpenAPI (Orchestrators)](https://www.cisco.com/c/en/us/td/docs/security/workload_security/secure_workload/user-guide/4_0/cisco-secure-workload-user-guide-on-prem-v40/secure-workload-openapis.html)
- [CSW Integration Requirements Matrix](https://www.cisco.com/go/secure-workload/requirements/integrations)
- [CSW Compatibility Matrix](https://www.cisco.com/c/m/en_us/products/security/secure-workload-compatibility-matrix.html)
- [VMware vSphere / vCenter documentation](https://docs.vmware.com/en/VMware-vSphere/index.html)
