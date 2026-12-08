# Infrastructure as Code with Terraform and OpenTofu

> **Difficulty**: Intermediate to Advanced  
> **Estimated Study Time**: 25 minutes  
> **Prerequisites**: Basic familiarity with cloud resources (servers, databases, buckets)  
> **Target Outcome**: Understand why clicking around cloud dashboards ("ClickOps") does not scale, and how Terraform/OpenTofu manages cloud resources using version-controlled code.

---

## Why This Matters (Plain-English Introduction)

When you first try AWS or GCP, you click buttons in the web console to create a database, a server, and a firewall rule. That works for one hobby project—until you need an identical staging environment, or someone accidentally deletes a firewall rule and nobody knows what setting it had.

**Infrastructure as Code (IaC)** means writing down your servers, databases, and networks in `.tf` text files instead of clicking in a dashboard. You can review infrastructure changes in GitHub Pull Requests, test them with `terraform plan` before anything changes, and recreate an entire environment in minutes.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Declarative** | Describing *what* you want to exist ("I want 1 Postgres DB and 1 S3 bucket"), rather than writing step-by-step scripts to create them. |
| **Idempotent** | Safe to run multiple times—if the S3 bucket already exists, Terraform does nothing instead of crashing or creating a duplicate. |
| **State File (`terraform.tfstate`)** | A JSON record keeping track of which real cloud resources Terraform created and currently manages. |
| **State Locking** | A lock (e.g., via DynamoDB) that stops two teammates from running `terraform apply` at the exact same time and corrupting state. |
| **`terraform plan`** | A safe "dry run" preview showing what will be created (`+`), updated (`~`), or destroyed (`-`) before making any real changes. |

---

## Technical Architecture: Declarative State Reconciliation Engine

Infrastructure as Code compares target configuration declarations against recorded state and live cloud resources to compute an execution graph:

```mermaid
graph TD
    HCLDeclarations["Target State: *.tf Code (VPC, RDS, ECS)"] --> TerraformCore[Terraform / OpenTofu Core Engine]
    
    subgraph State Consistency & Locking
        RemoteStorage[Remote Encrypted State: AWS S3 / GCS] <-->|Read / Write State JSON| TerraformCore
        DistributedLock[Distributed State Lock: DynamoDB / Consul] <-->|Acquire / Release Lock| TerraformCore
    end
    
    TerraformCore <-->|Query Current Live State| CloudAPIs[Cloud Provider APIs: AWS / GCP / Azure]
    
    TerraformCore --> PlanOutput["Execution Plan Graph: Calculate Add (+), Modify (~), Destroy (-)"]
    PlanOutput --> ApplyApproval{"Manual / CI Approval Gate"}
    
    ApplyApproval -->|Approved| IdempotentApply[Idempotent Apply: API Mutations to Cloud Providers]
    IdempotentApply --> LiveInfra[Live Infrastructure Converged to Target State]
```

---

## Principles of Infrastructure as Code

- **Declarative**: Express target infrastructure states rather than imperative execution scripts.
- **Idempotent**: Re-executing infrastructure code converges safely toward the defined state.
- **Auditable**: Infrastructure modifications are reviewed through standard pull requests.

---

## Modular Architecture Layout

```text
terraform/
├── main.tf        # Provider definitions and module calls
├── variables.tf   # Environment inputs
├── outputs.tf     # Exported attributes (VPC IDs, endpoints)
├── backend.tf     # Remote state configuration with locking
└── modules/
    ├── vpc/
    ├── database/
    └── compute/
```

### Remote State Configuration (`backend.tf`):
```hcl
terraform {
  required_version = ">= 1.7.0"
  backend "s3" {
    bucket         = "company-terraform-state-prod"
    key            = "services/aura-api/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "terraform-state-locks"
    encrypt        = true
  }
}
```

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Committing `terraform.tfstate` to Git** | State files often contain database passwords and sensitive cloud IDs in plain JSON. | Add `*.tfstate*` to `.gitignore` and store state in an encrypted remote backend (S3/GCS) with locking. |
| **Manual "ClickOps" edits in the AWS/GCP console** | Quick fixes in the web UI cause "state drift" from your `.tf` files. | Make all infrastructure changes in `.tf` files and apply them via `terraform plan` -> PR -> `terraform apply`. |
| **Running `terraform apply` without reviewing `plan`** | A small typo can destroy and recreate a production database. | Always inspect `terraform plan` output carefully—especially any lines marked `- destroy` or `-/+ replace`. |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **What does "declarative" mean in Terraform?**
   <details>
   <summary>Reveal Answer</summary>
   You declare the desired end state (e.g., "I want 2 servers and 1 database"), and Terraform figures out the exact API calls needed to reach that state.
   </details>

2. **Why should `terraform.tfstate` be stored in a remote backend (like S3 + DynamoDB) instead of on your laptop?**
   <details>
   <summary>Reveal Answer</summary>
   Remote backends let your whole team share one source of truth, encrypt sensitive state data, and lock the state so two engineers cannot corrupt it at the same time.
   </details>

3. **What command previews changes without modifying any real cloud resources?**
   <details>
   <summary>Reveal Answer</summary>
   <code>terraform plan</code>.
   </details>

### Hands-On Mini-Exercise (10 Minutes)
1. Install OpenTofu or Terraform (`brew install opentofu` / `winget install OpenTofu.Tofu`).
2. Create a folder with a `main.tf` using the `local_file` resource to create a `hello.txt` file, then run `tofu init`, `tofu plan`, and `tofu apply` to watch declarative state in action locally with zero cloud cost!

---

## References & Next Steps

- [OpenTofu / Terraform Documentation](https://opentofu.org/docs/)
- **Next Guide**: [Zero-Downtime Deployment Strategies](./zero-downtime-deployments.md)

---

## Contributor Challenges
- [ ] Pulumi versus Terraform architectural comparison.
- [ ] Local cloud development with LocalStack.
