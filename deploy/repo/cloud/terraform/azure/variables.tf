# Set by ./eax-cloud in work/cloud/azure/vars.tfvars.json: change them with its options or there, then deploy again.

variable "name" {
  description = "The installation's name in Azure (eax-<first part of the domain>): its resource group"
  type        = string
}

variable "domain" {
  description = "The address people open (a name of your own domain); reports., docs. and jenkins. under it too"
  type        = string
}

variable "location" {
  description = "The Azure location"
  type        = string
}

variable "rendered_file" {
  description = "work/cloud/azure/rendered.json: every container, made by eax-cloud from cloud/services.json"
  type        = string
}

variable "started" {
  description = "false: everything made, the containers not started (the setup job runs first)"
  type        = bool
  default     = false
}

variable "domain_ready" {
  description = "Kept for the same variables as AWS: on Azure eax-cloud binds the domain once its records are there"
  type        = bool
  default     = false
}

variable "with_jenkins" {
  description = "Jenkins at jenkins.<domain>"
  type        = bool
  default     = true
}

variable "set_secrets" {
  description = "The passwords and keys you set yourself (eax-cloud secret set NAME), kept in the same Key Vault"
  type        = list(string)
  default     = []
}

variable "deletion_protection" {
  description = "Kept for the same variables as AWS (Azure: a delete lock is yours to add)"
  type        = bool
  default     = true
}

variable "vnet_cidr" {
  description = "The network's addresses"
  type        = string
  default     = "10.41.0.0/16"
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

variable "db_sku" {
  description = "The database's size"
  type        = string
  default     = "GP_Standard_D2ds_v5"
}

variable "db_storage_mb" {
  description = "The database's storage to start with (it grows by itself)"
  type        = number
  default     = 65536
}

variable "db_geo_backup" {
  description = "The database's backups copied to the paired region too"
  type        = bool
  default     = false
}

variable "storage_replication" {
  description = "The file share's copies: LRS (one zone) or ZRS (three zones)"
  type        = string
  default     = "ZRS"
}

variable "share_gb" {
  description = "The file share's size"
  type        = number
  default     = 100
}

variable "backup_days" {
  description = "How long each day's backup is kept (the database: at most 35)"
  type        = number
  default     = 35
}

variable "log_days" {
  description = "How long Log Analytics keeps the containers' logs"
  type        = number
  default     = 30
}
