# Set by ./eax-cloud in work/cloud/aws/vars.tfvars.json: change them with its options or there, then deploy again.

variable "name" {
  description = "The installation's name in AWS (eax-<first part of the domain>)"
  type        = string
}

variable "domain" {
  description = "The address people open (a name of your own domain); reports., docs. and jenkins. under it too"
  type        = string
}

variable "region" {
  description = "The AWS region"
  type        = string
}

variable "rendered_file" {
  description = "work/cloud/aws/rendered.json: every container, made by eax-cloud from cloud/services.json"
  type        = string
}

variable "started" {
  description = "false: everything made, the containers not started (the setup job runs first)"
  type        = bool
  default     = false
}

variable "domain_ready" {
  description = "true once the DNS records are there: the certificate is checked and the https listener made"
  type        = bool
  default     = false
}

variable "with_jenkins" {
  description = "Jenkins at jenkins.<domain>"
  type        = bool
  default     = true
}

variable "set_secrets" {
  description = "The passwords and keys you set yourself (eax-cloud secret set NAME), read from <name>/own"
  type        = list(string)
  default     = []
}

variable "vpc_cidr" {
  description = "The network's addresses"
  type        = string
  default     = "10.40.0.0/16"
}

variable "allowed_cidrs" {
  description = "Who may reach the front door (everyone by default; your offices' ranges to narrow it)"
  type        = list(string)
  default     = ["0.0.0.0/0"]
}

variable "db_version" {
  description = "PostgreSQL's major version (EA Explorer's laptop and server images use 17)"
  type        = string
  default     = "17"
}

variable "db_class" {
  description = "The database's size"
  type        = string
  default     = "db.t4g.medium"
}

variable "db_storage_gb" {
  description = "The database's storage to start with (it grows to ten times this by itself)"
  type        = number
  default     = 50
}

variable "db_multi_az" {
  description = "A standby copy of the database in a second zone"
  type        = bool
  default     = false
}

variable "deletion_protection" {
  description = "The database cannot be deleted (eax-cloud teardown turns it off first)"
  type        = bool
  default     = true
}

variable "backup_days" {
  description = "How long AWS Backup keeps each day's backup of the database and the files"
  type        = number
  default     = 35
}

variable "log_days" {
  description = "How long CloudWatch keeps the containers' logs"
  type        = number
  default     = 30
}

variable "arm" {
  description = "Run on ARM (Graviton): our images are published for both"
  type        = bool
  default     = false
}
