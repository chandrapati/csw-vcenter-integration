# Cisco Secure Workload → VMware vCenter Integration Guide

![Visitors](https://visitor-badge.laobi.icu/badge?page_id=chandrapati.csw-vcenter-integration&left_text=visitors)
[![GitHub stars](https://img.shields.io/github/stars/chandrapati/csw-vcenter-integration?style=social)](https://github.com/chandrapati/csw-vcenter-integration/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/chandrapati/csw-vcenter-integration?style=social)](https://github.com/chandrapati/csw-vcenter-integration/network/members)
[![Last commit](https://img.shields.io/github/last-commit/chandrapati/csw-vcenter-integration)](https://github.com/chandrapati/csw-vcenter-integration/commits/main)

A step-by-step, **beginner-friendly** integration guide for **VMware vCenter Server** + **Cisco Secure Workload (CSW)** — covering **VM inventory identity** (hostname / IP / BIOS UUID) and **vCenter tag & category label import** via the **vSphere REST API**.

[![Cisco Secure Workload](https://img.shields.io/badge/Cisco-Secure%20Workload-00205B?logo=cisco&logoColor=white)](https://www.cisco.com/go/secureworkload)
[![VMware vCenter](https://img.shields.io/badge/VMware-vCenter-607078?logo=vmware&logoColor=white)](https://docs.vmware.com/en/VMware-vSphere/index.html)
[![Integration](https://img.shields.io/badge/Integration-External%20Orchestrator-007BC7)](https://www.cisco.com/c/m/en_us/products/security/secure-workload-compatibility-matrix.html)

> **⚠ Disclaimer:** This is a **community reference guide** prepared by Cisco Solutions Engineering — not an official Cisco product document. Always refer to the [official Cisco Secure Workload documentation](https://www.cisco.com/c/en/us/support/security/tetration/series.html) and the [Compatibility Matrix](https://www.cisco.com/c/m/en_us/products/security/secure-workload-compatibility-matrix.html) for authoritative, up-to-date guidance.

---

## What This Covers

| Area | Detail |
|---|---|
| **Integration type** | External Orchestrator (`type: VMware vCenter`, `orch_type: vcenter`) |
| **Data imported** | Virtual machines (hostname, IP, BIOS UUID) + **vCenter tags & categories** → labels |
| **Transport** | HTTPS **vSphere API** (TCP/443), read-only |
| **Enforcement** | ❌ Not supported for vCenter — enforce on the VMs via **CSW agents** (or Secure Firewall) |
| **Visibility** | ❌ No flow visibility from vCenter (label / identity import only) |
| **Connectivity** | Direct (on-prem) or via **Secure Connector** tunnel (SaaS / non-routable) |
| **Result** | `orchestrator_*` labels incl. `orchestrator_<Category>=<Tag>`; VM identity on inventory |
| **Verified against** | CSW 4.x on-prem and SaaS; VMware vCenter 6.5+ |

---

## Quick Start

### Prerequisites
- vCenter Server 6.5+ with reachable **vSphere API** (HTTPS/443)
- vCenter service account — **Read-only** role, applied at root with **Propagate to children**
- **VMware Tools** on guests (for hostname/IP import)
- CSW 4.x with Site Admin / Root Scope Owner rights
- (SaaS only) a healthy **Secure Connector** tunnel
- Firewall: HTTPS (TCP/443) CSW → vCenter FQDN / IP

### Steps (summary)
1. `Manage → Workloads → External Orchestrators → Create New Configuration`
2. **Type = VMware vCenter**; enter Name, Username, Password
3. **Hosts List** → vCenter FQDN/IP, port `443` (point at vCenter, not ESXi hosts)
4. Set **Delta Interval ≥ 600s (10 min)**; check **Secure Connector Tunnel** for SaaS
5. **Create** (first snapshot completes asynchronously)
6. Build **scopes / policy** from the imported `orchestrator_*` labels

### Verify
1. `Investigate → Inventory Search`
2. Run `orchestrator_system/orch_type = vcenter`
3. Confirm a vCenter category shows up, e.g. `orchestrator_Environment = Production`

See the [full step-by-step guide](CSW-vCenter-Integration-Guide.md) or [open the HTML version](CSW-vCenter-Integration-Guide.html).

---

## Architecture Diagram

![CSW and VMware vCenter Integration Architecture](csw-vcenter-architecture.png)

*The External Orchestrator (HTTPS vSphere API) imports VM identity and vCenter tags/categories as labels. vCenter is label-import only — there is no enforcement path back to vCenter; CSW enforces on the workloads via agents.*

---

## Video References

> There is currently **no dedicated CSW + vCenter video**. The videos below cover the **same external-orchestrator / label-import pattern** and general CSW concepts — useful analogs. See the guide's [§9](CSW-vCenter-Integration-Guide.md#9-video-references).

| Video | Why it's relevant |
|---|---|
| [Connector Overview](https://youtu.be/H6QxuouzeC8) | External orchestrator / connector context-enrichment pattern |
| [Cisco Secure Workload: Labels](https://www.youtube.com/watch?v=NLoZq0wiTU8) | How imported labels (vCenter tags) drive policy |
| [Cisco Secure Workload: Scopes](https://www.youtube.com/watch?v=3KBmanCNm4U) | Turn vCenter labels into a scope tree |
| [CSW-User-Education library](https://github.com/chandrapati/CSW-User-Education) | Full curated CSW learning path |

---

## Files in This Repo

| File | Description |
|---|---|
| [`README.md`](README.md) | This file — quick start and overview |
| [`CSW-vCenter-Integration-Guide.md`](CSW-vCenter-Integration-Guide.md) | Full step-by-step guide (Markdown source) |
| [`CSW-vCenter-Integration-Guide.html`](CSW-vCenter-Integration-Guide.html) | Styled HTML — open in browser |
| [`csw-vcenter-architecture.png`](csw-vcenter-architecture.png) | Architecture diagram |
| [`make_architecture.py`](make_architecture.py) | Regenerate the architecture diagram (requires matplotlib) |
| [`build.sh`](build.sh) | Regenerate HTML/PDF from Markdown (requires pandoc + Chrome) |
| [`docs/CUSTOMER-HANDOFF.md`](docs/CUSTOMER-HANDOFF.md) | Checklist to hand to the customer's VMware / virtualization team |
| [`docs/00-official-references.md`](docs/00-official-references.md) | Authoritative Cisco + VMware doc links |

---

## Imported Labels — Quick Reference

| Key | Value |
|---|---|
| `orchestrator_system/orch_type` | `vcenter` |
| `orchestrator_system/name` | *(orchestrator name)* |
| `orchestrator_system/cluster_id` / `cluster_name` | *(orchestrator identity)* |
| `orchestrator_<CategoryName>` | *(vCenter tag value, e.g. `orchestrator_Environment=Production`)* |

> **Important:** vCenter **category names** become the label **key** (prefixed `orchestrator_`) and the **tag value** becomes the label **value**. vCenter **custom attributes are NOT imported** — only **tags & categories**. VM **hostname/IP** import requires **VMware Tools**. There is **no enforcement** to vCenter.

---

## Step-by-Step Guides

Hands-on integration and deployment guides — follow these top to bottom to build out a deployment:

| Guide | Description | Best for |
|-------|-------------|---------|
| [Agent Installation](https://github.com/chandrapati/CSW-Agent-Installation-Guide) | Deploy CSW agents on Linux / Windows / cloud | Day-1 sensor deployment |
| [Kubernetes](https://github.com/chandrapati/csw-kubernetes-integration) | K8s connector + DaemonSet: pod/service labels, flow visibility, iptables enforcement, CVE scanning | Container segmentation (EKS/AKS/GKE/upstream) |
| [OpenShift](https://github.com/chandrapati/csw-openshift-integration) | OpenShift connector + DaemonSet (privileged SCC): project/pod/service labels, flows, iptables enforcement, CVE scanning | Red Hat OpenShift segmentation |
| [Policy Lifecycle](https://github.com/chandrapati/CSW-Policy-Lifecycle) | Policy discovery → enforcement workflow | Policy management |
| [vCenter](https://github.com/chandrapati/csw-vcenter-integration) | VMware vCenter VM identity + tag/category label import | Virtualization-driven policy |
| [ISE / pxGrid](https://github.com/chandrapati/csw-ise-integration) | ISE/pxGrid: user-identity–aware microsegmentation | Identity & Zero Trust |
| [AnyConnect NVM](https://github.com/chandrapati/csw-anyconnect-nvm) | Endpoint process flows + user identity via NVM | Endpoint telemetry |
| [ServiceNow CMDB](https://github.com/chandrapati/csw-servicenow-integration) | ServiceNow CMDB label enrichment for workload scopes | CMDB-driven policy |
| [Infoblox](https://github.com/chandrapati/csw-infoblox-integration) | Infoblox IPAM/DNS extensible-attribute label enrichment | IPAM/DNS-driven policy |
| [F5 BIG-IP](https://github.com/chandrapati/csw-f5-integration) | F5 virtual-server labels, policy enforcement, IPFIX flow visibility | Load balancer segmentation |
| [NetScaler ADC](https://github.com/chandrapati/csw-netscaler-integration) | NetScaler LB virtual-server labels + ACL policy enforcement | Load balancer segmentation |
| [Edge Connector](https://github.com/chandrapati/csw-edge-connector) | Edge appliance: ISE/AD/ServiceNow labels + Syslog/Email/Slack/PagerDuty/Kinesis alerts | Enrichment & alerting |
| [Ingest Connector](https://github.com/chandrapati/csw-ingest-connector) | Ingest appliance: NetFlow v9 / IPFIX / NSEL / ERSPAN flow ingest | Agentless flow visibility |
| [Secure Connector](https://github.com/chandrapati/csw-secure-connector) | SaaS reverse-tunnel proxy to private orchestrator APIs (no inbound holes) | SaaS → on-prem reachability |
| [AWS Connector](https://github.com/chandrapati/csw-aws-connector) | EC2 tag ingestion + VPC flow logs + Security Group enforcement | AWS workloads |
| [Azure Connector](https://github.com/chandrapati/csw-azure-connector) | Azure VM tag ingestion + VNet flow logs + NSG enforcement | Azure workloads |
| [GCP Connector](https://github.com/chandrapati/csw-gcp-connector) | GCE label ingestion + VPC flow logs + firewall enforcement | GCP workloads |
| [NetFlow](https://github.com/chandrapati/csw-netflow-integration) | NetFlow v9/IPFIX agentless flow ingestion from switches | Network fabric visibility |
| [ERSPAN](https://github.com/chandrapati/csw-erspan-integration) | Agentless packet mirroring for legacy / OT / IoT devices | Deep agentless visibility |
| [Secure Firewall](https://github.com/chandrapati/CSW-Secure-Firewall-Integration-Guide) | NSEL flow ingestion from Cisco Secure Firewall (FTD/ASA) | Firewall flow visibility |
| [Siwapp Lab App (vSphere)](https://github.com/chandrapati/siwapp-app-vsphere) | Terraform multi-tier demo app (PostgreSQL + HAProxy + Elixir) on any vCenter lab — a realistic east-west segmentation target | Lab / POV demo workloads |
| [Splunk Integration](https://github.com/chandrapati/csw-splunk-integration) | CSW syslog alerts → Splunk SIEM | SecOps / SIEM teams |

## Resources

Learning paths, reference material, and day-2 tooling:

| Resource | Description | Best for |
|----------|-------------|---------|
| [User Education](https://github.com/chandrapati/CSW-User-Education) | Onboarding guides, concept explainers, and curated video library | New CSW users |
| [Compliance Mapping](https://github.com/chandrapati/CSW-Compliance-Mapping) | Map CSW controls to NIST, PCI-DSS, HIPAA, CIS | Compliance & audit |
| [Tenant Insights](https://github.com/chandrapati/CSW-Tenant-Insights) | Tenant-level reporting and analytics | Visibility metrics |
| [Operations Toolkit](https://github.com/chandrapati/CSW-Operations-Toolkit) | Day-2 ops scripts: health checks, reporting, policy analysis | Ongoing operations |
| [Tetragon (eBPF) for Segmentation](https://github.com/chandrapati/tetragon-ebpf-segmentation) | What Tetragon is in the eBPF world and its role in segmentation — and how it fits next to Cilium & Secure Workload | eBPF / runtime enforcement |

> **Suggested customer journey:**
> User Education → Agent Installation → vCenter → Policy Lifecycle → ISE/pxGrid → ServiceNow CMDB → Infoblox → F5 BIG-IP → NetScaler ADC → Splunk Integration → Compliance Mapping → Operations Toolkit
