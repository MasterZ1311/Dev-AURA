# Terraform and OpenTofu Complete Reference

A complete, beginner-friendly reference manual for Infrastructure as Code (IaC) using Terraform (`terraform`) and OpenTofu (`tofu`). All CLI subcommands and HCL syntax shown below work identically in both `terraform` and `tofu` unless noted otherwise.

---

## Core Concepts in Plain English

- **Infrastructure as Code (IaC)**: Defining cloud resources (VPCs, databases, Kubernetes clusters, DNS records) in version-controlled configuration files instead of clicking through cloud consoles.
- **HCL (HashiCorp Configuration Language)**: The declarative language used in `.tf` files to describe *what* infrastructure you want, rather than *how* to script each API call.
- **Provider**: A plugin (e.g., AWS, GCP, Azure, Cloudflare) that translates HCL resource blocks into real cloud API calls.
- **State (`terraform.tfstate`)**: A JSON file that maps your HCL resource names to real-world cloud resource IDs. Terraform/OpenTofu uses state to calculate what needs to be created, updated, or destroyed.

---

## Complete CLI Command Reference

### init

Initializes a working directory containing `.tf` files. It downloads required providers, initializes modules, and configures the remote state backend. Always run `init` first in a new directory or after adding a provider/module.

**Syntax:**

```bash
terraform init [OPTIONS]
# OpenTofu equivalent:
tofu init [OPTIONS]
```

**Most Useful Flags:**

| Flag | Description |
| :--- | :--- |
| `-upgrade` | Upgrades installed provider plugins and modules to the newest versions allowed by your version constraints and updates `.terraform.lock.hcl`. |
| `-reconfigure` | Reconfigures the backend, ignoring any previously saved local backend configuration. |
| `-migrate-state` | Migrates existing state from an old backend to a newly configured backend. |

**Real-World Examples:**

```bash
# Initialize providers and backend in a fresh repo
terraform init

# Upgrade providers to the latest patch/minor versions allowed in required_providers
terraform init -upgrade
```

---

### validate

Checks whether the configuration files in the directory are syntactically valid and internally consistent (e.g., valid attribute names, matching variable types), without accessing remote state or cloud APIs.

**Syntax:**

```bash
terraform validate [OPTIONS]
```

**Real-World Example:**

```bash
# Run in CI before planning to catch syntax or reference errors fast
terraform validate
```

---

### fmt

Automatically reformats `.tf` and `.tfvars` files to canonical HCL style (consistent indentation, alignment, and spacing).

**Syntax:**

```bash
terraform fmt [OPTIONS] [DIR]
```

**Most Useful Flags:**

| Flag | Description |
| :--- | :--- |
| `-check` | Returns a non-zero exit code if any files are not properly formatted (does not modify files; ideal for CI). |
| `-recursive` | Also formats `.tf` files in subdirectories (e.g., `modules/`). |
| `-diff` | Displays a diff of formatting changes. |

**Real-World Examples:**

```bash
# Format all files recursively across the repo
terraform fmt -recursive

# Fail a CI check if code is unformatted
terraform fmt -check -recursive
```

---

### plan

Creates an execution plan by comparing your HCL code against the current state and real cloud resources. It shows every resource that will be created (`+`), updated in-place (`~`), or destroyed/replaced (`-` / `-/+`) **without making any changes**.

**Syntax:**

```bash
terraform plan [OPTIONS]
```

**Most Useful Flags:**

| Flag | Description |
| :--- | :--- |
| `-out=<FILE>` | Saves the exact calculated plan to a binary file so `apply` executes *only* what was reviewed. |
| `-var="KEY=VALUE"` | Sets an input variable on the command line. |
| `-var-file=<FILE>` | Loads variable values from a `.tfvars` file (e.g., `prod.tfvars`). |
| `-destroy` | Generates a plan to destroy all managed resources (safe preview before `destroy`). |

**Real-World Example:**

```bash
# Generate and save a plan for production
terraform plan -var-file="env/prod.tfvars" -out=tfplan.binary
```

---

### apply

Executes the actions proposed in a plan to create, update, or delete real infrastructure.

**Syntax:**

```bash
terraform apply [OPTIONS] [PLAN_FILE]
```

**Most Useful Flags:**

| Flag | Description |
| :--- | :--- |
| `-auto-approve` | Skips the interactive `yes` confirmation prompt (use in automated CI/CD or with a saved plan file). |
| `-var-file=<FILE>` | Passes a variable file when not using a saved plan file. |
| `-target=<ADDRESS>` | Limits apply to a specific resource (emergency use only; avoid in normal workflows). |

**Real-World Examples:**

```bash
# Apply a previously reviewed plan file (no prompt needed when a plan file is given)
terraform apply tfplan.binary

# Interactive apply in development
terraform apply -var-file="env/dev.tfvars"

# Non-interactive apply in CI/CD
terraform apply -auto-approve -var-file="env/staging.tfvars"
```

---

### destroy

Destroys **all** remote infrastructure managed by the current workspace and state file.

**Syntax:**

```bash
terraform destroy [OPTIONS]
```

**Most Useful Flags:**

| Flag | Description |
| :--- | :--- |
| `-auto-approve` | Skips the interactive confirmation prompt. |
| `-target=<ADDRESS>` | Destroys only a specific resource and its dependents. |

> **Safety Warning**: `terraform destroy` permanently deletes databases, storage buckets, networks, and compute instances. Never run `terraform destroy -auto-approve` against production. Always run `terraform plan -destroy` first to inspect every resource that will be deleted, and verify your active workspace (`terraform workspace show`) before confirming.

**Real-World Example:**

```bash
# Tear down an ephemeral feature-branch environment
terraform destroy -var-file="env/ephemeral.tfvars"
```

---

### state

Inspects and surgically modifies the state file without touching real cloud resources.

| Subcommand | What It Does |
| :--- | :--- |
| `terraform state list` | Lists all resource addresses currently tracked in state. |
| `terraform state show <addr>` | Prints all attributes stored in state for a single resource. |
| `terraform state mv <src> <dst>` | Renames a resource in state or moves it into/out of a module without destroying and recreating the real cloud resource. |
| `terraform state rm <addr>` | Stops Terraform from managing a resource by removing it from state (the real cloud resource stays running). |

> **Safety Warning**: Modifying state directly with `state mv` or `state rm` can cause Terraform to lose track of live resources or recreate them on the next apply if the HCL code does not match. Back up your state file before running state mutations.

**Real-World Examples:**

```bash
# List all tracked resources
terraform state list

# Inspect a specific database resource in state
terraform state show aws_db_instance.main

# Refactor a resource into a module without recreating it
terraform state mv aws_s3_bucket.uploads module.storage.aws_s3_bucket.uploads

# Detach a legacy bucket from Terraform management without deleting it in AWS
terraform state rm aws_s3_bucket.legacy_archive
```

---

### import

Brings an existing, manually created cloud resource under Terraform/OpenTofu management by recording it in the state file.

**Syntax:**

```bash
terraform import [OPTIONS] <RESOURCE_ADDRESS> <CLOUD_RESOURCE_ID>
```

Note: You must first write the matching `resource` block in your `.tf` files (or use an `import {}` block in modern Terraform 1.5+ / OpenTofu 1.7+).

**Real-World Example:**

```bash
# Import an existing S3 bucket named "company-audit-logs" into state
terraform import aws_s3_bucket.audit_logs company-audit-logs
```

---

### output

Prints the values of `output` blocks from the current state (such as load balancer URLs, VPC IDs, or cluster endpoints).

**Syntax:**

```bash
terraform output [OPTIONS] [NAME]
```

**Most Useful Flags:**

| Flag | Description |
| :--- | :--- |
| `-raw` | Prints the raw string without quotes (useful for shell scripts). |
| `-json` | Prints all outputs as machine-readable JSON. |

**Real-World Examples:**

```bash
# Print all outputs
terraform output

# Extract a raw endpoint URL for a deployment script
API_URL=$(terraform output -raw api_endpoint)
```

---

### workspace

Manages multiple isolated state files (workspaces) for the same HCL configuration (e.g., `dev`, `staging`, `prod`).

| Subcommand | What It Does |
| :--- | :--- |
| `terraform workspace list` | Lists all workspaces and marks the active one with `*`. |
| `terraform workspace new <name>` | Creates a new workspace and switches to it. |
| `terraform workspace select <name>` | Switches to an existing workspace. |
| `terraform workspace show` | Prints the name of the currently active workspace. |

**Real-World Example:**

```bash
terraform workspace list
terraform workspace new staging
terraform workspace select prod
```

---

### graph

Generates a visual dependency graph of your resources in DOT format, which can be rendered into an image with Graphviz (`dot`).

**Syntax:**

```bash
terraform graph [OPTIONS]
```

**Real-World Example:**

```bash
# Generate an SVG dependency diagram (requires graphviz installed)
terraform graph | dot -Tsvg > infra-graph.svg
```

---

## HCL Building Blocks

### terraform {}

Configures Terraform/OpenTofu settings itself: minimum CLI version, required provider sources/versions, and the remote state backend.

```hcl
terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.40"
    }
  }

  backend "s3" {
    bucket         = "my-org-terraform-state"
    key            = "prod/orders-api/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "terraform-state-locks"
  }
}
```

---

### provider {}

Configures authentication, region, and default tags for a specific cloud or service provider.

```hcl
provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}
```

---

### resource

Declares a real infrastructure object that Terraform/OpenTofu creates, updates, and destroys.

```hcl
resource "aws_s3_bucket" "assets" {
  bucket = "${var.project_name}-${var.environment}-assets"
}
```

---

### data

Queries **read-only** information about existing resources (such as the latest Ubuntu AMI, an existing VPC, or current AWS account ID) without managing them.

```hcl
data "aws_caller_identity" "current" {}

data "aws_vpc" "default" {
  default = true
}
```

---

### variable

Declares input parameters for your configuration or module, with optional type constraints, defaults, and validation rules.

```hcl
variable "environment" {
  description = "Deployment environment name"
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be dev, staging, or prod."
  }
}
```

---

### locals

Defines internal computed values or reusable expressions to avoid repeating logic across multiple resources.

```hcl
locals {
  name_prefix = "${var.project_name}-${var.environment}"
  is_prod     = var.environment == "prod"
}
```

---

### output

Exposes values from your configuration so operators, CI scripts, or parent modules can read them.

```hcl
output "assets_bucket_arn" {
  description = "ARN of the created S3 assets bucket"
  value       = aws_s3_bucket.assets.arn
}
```

---

### module

Calls a reusable group of `.tf` files (from a local folder, Git repository, or Terraform Registry) to standardize infrastructure patterns.

```hcl
module "app_vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 5.5"

  name = local.name_prefix
  cidr = "10.0.0.0/16"
  azs  = ["us-east-1a", "us-east-1b"]
}
```

---

### for_each vs count

Both `for_each` and `count` create multiple instances of a `resource` or `module`, but they behave very differently when items are added or removed.

| Feature | `count` | `for_each` |
| :--- | :--- | :--- |
| **Input type** | Integer (`0`, `1`, `3`) | Map or Set of strings |
| **State indexing** | Numeric index (`[0]`, `[1]`, `[2]`) | String key (`["api"]`, `["worker"]`) |
| **Deleting a middle item** | Shifts all subsequent indices, causing unintended destroy/recreate! | Deletes **only** the removed key; all other items stay untouched. |
| **Best used for** | Conditional toggle (`count = var.enable_waf ? 1 : 0`) or identical unnamed replicas. | Creating named resources from a list or map (buckets, IAM users, subnets). |

**Examples:**

```hcl
# count: conditional feature toggle
resource "aws_cloudwatch_log_group" "debug" {
  count = var.enable_debug_logs ? 1 : 0
  name  = "/app/${var.environment}/debug"
}

# for_each: stable key-indexed resources
variable "buckets" {
  type    = set(string)
  default = ["uploads", "exports", "backups"]
}

resource "aws_s3_bucket" "service_buckets" {
  for_each = var.buckets
  bucket   = "${local.name_prefix}-${each.key}"
}
```

---

## Remote State, Locking, and Drift Detection

### Remote State

Storing `terraform.tfstate` on your laptop breaks team collaboration and risks losing state (or leaking secrets stored in state). Always store state in a **remote backend** such as:
- **AWS S3** (with encryption at rest and versioning enabled)
- **Google Cloud Storage (GCS)**
- **Azure Blob Storage**
- **HCP Terraform / Terraform Cloud**

### State Locking

If two engineers (or two CI jobs) run `terraform apply` at the same time, they can corrupt the state file or create duplicate resources. **State locking** prevents concurrent writes:
- On AWS S3, enable locking via `use_lockfile = true` (Terraform 1.10+ / OpenTofu 1.10+) or a `dynamodb_table` lock table.
- On GCS and Azure Blob Storage, locking is built into the backend natively.
- If a CI job crashes mid-apply and leaves a stale lock, inspect carefully before running `terraform force-unlock <LOCK_ID>`.

### Drift Detection

**Drift** happens when someone manually changes a resource in the cloud console (e.g., opening a security group port) so live infrastructure no longer matches your `.tf` files.

- `terraform plan` automatically refreshes state against live cloud APIs and reports any drift.
- `terraform plan -refresh-only` checks for drift and updates state without proposing changes to real infrastructure.
- Run a scheduled CI job (`terraform plan -detailed-exitcode`) daily: exit code `0` means no drift, `1` means error, and `2` means drift was detected.

---

## Related Manuals

- [Docker and Docker Compose Complete Reference](./docker-and-compose-complete.md)
- [Kubernetes and Zero-Downtime Deployment Commands](./kubernetes-and-deployment-commands.md)
- [GitHub Actions YAML Reference](./github-actions-yaml-reference.md)
