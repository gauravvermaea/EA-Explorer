# EA Explorer on Azure as native containers (Release 14.10, D991, D993, D995): Azure Container Apps (apps and jobs) in
# a network of their own, Azure Database for PostgreSQL (flexible server), Azure Files for the files, Key Vault for every
# password and key, Log Analytics for the logs, Azure Backup for the files (the database keeps its own backups). Your
# domain is bound to the front door with a certificate Azure makes (eax-cloud does it, once the DNS records are there).
#
# Run by ./eax-cloud (cloud/eax_cloud.py), never by hand. The same containers as on a laptop or server; nothing of EA
# Explorer is changed for the cloud.

terraform {
  required_version = ">= 1.6"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.10" }
    random  = { source = "hashicorp/random", version = "~> 3.6" }
  }
  backend "local" {}   # the path is given by eax-cloud: work/cloud/azure/terraform.tfstate (it holds the passwords)
}

provider "azurerm" {
  features {
    key_vault { purge_soft_delete_on_destroy = false }
  }
}

data "azurerm_client_config" "me" {}

locals {
  spec      = jsondecode(file(var.rendered_file))
  all       = local.spec.services
  services  = { for k, v in local.all : k => v if v.kind == "service" }
  jobs      = { for k, v in local.all : k => v if v.kind == "job" }
  init      = local.all["api"].image
  generated = [for n, k in local.spec.secrets : n if k == "generate"]
  # Key Vault names: letters, digits and dashes; Container Apps' secret names: lower case
  kv_name   = { for n, k in local.spec.secrets : n => replace(n, "_", "-") }
  app_name  = { for n, k in local.spec.secrets : n => lower(replace(n, "_", "-")) }
  secret_values = { for n, k in local.spec.secrets : n => (
    k == "generate" ? random_password.s[n].result :
    startswith(k, "same:") ? random_password.s[trimprefix(k, "same:")].result : ""
  ) if k != "empty" }
  # which passwords each container gets: those made here, and those you set yourself (eax-cloud secret set NAME)
  wanted = { for k, v in local.all : k => [for s in v.secrets : s if contains(keys(local.secret_values), s) || contains(var.set_secrets, s)] }
  tags   = { "eaexplorer:installation" = var.name, "eaexplorer:managed-by" = "eax-cloud" }
  short  = substr(replace(var.name, "-", ""), 0, 14)
  writable = { for k, v in local.all : k => [for m in v.mounts : m if !m.ro] }
}

resource "azurerm_resource_group" "eax" {
  name     = var.name
  location = var.location
  tags     = local.tags
}

# ---------------------------------------------------------------- the network
resource "azurerm_virtual_network" "eax" {
  name                = var.name
  location            = var.location
  resource_group_name = azurerm_resource_group.eax.name
  address_space       = [var.vnet_cidr]
}

resource "azurerm_subnet" "apps" {
  name                 = "apps"
  resource_group_name  = azurerm_resource_group.eax.name
  virtual_network_name = azurerm_virtual_network.eax.name
  address_prefixes     = [cidrsubnet(var.vnet_cidr, 7, 0)]   # a /23, as Container Apps asks
  delegation {
    name = "apps"
    service_delegation { name = "Microsoft.App/environments" }
  }
}

resource "azurerm_subnet" "db" {
  name                 = "db"
  resource_group_name  = azurerm_resource_group.eax.name
  virtual_network_name = azurerm_virtual_network.eax.name
  address_prefixes     = [cidrsubnet(var.vnet_cidr, 8, 10)]
  service_endpoints    = ["Microsoft.Storage"]
  delegation {
    name = "db"
    service_delegation { name = "Microsoft.DBforPostgreSQL/flexibleServers" }
  }
}

resource "azurerm_private_dns_zone" "db" {
  name                = "${var.name}.private.postgres.database.azure.com"
  resource_group_name = azurerm_resource_group.eax.name
}

resource "azurerm_private_dns_zone_virtual_network_link" "db" {
  name                  = "db"
  private_dns_zone_name = azurerm_private_dns_zone.db.name
  resource_group_name   = azurerm_resource_group.eax.name
  virtual_network_id    = azurerm_virtual_network.eax.id
}

# ---------------------------------------------------------------- the passwords and keys
resource "random_password" "s" {
  for_each = toset(local.generated)
  length   = 32
  special  = false   # letters and digits: safe in a URL and a shell, so the URL-encoded copies are the same
}

resource "azurerm_user_assigned_identity" "apps" {
  name                = "${var.name}-apps"
  location            = var.location
  resource_group_name = azurerm_resource_group.eax.name
}

resource "azurerm_key_vault" "eax" {
  name                       = "kv${local.short}${substr(md5(azurerm_resource_group.eax.id), 0, 6)}"
  location                   = var.location
  resource_group_name        = azurerm_resource_group.eax.name
  tenant_id                  = data.azurerm_client_config.me.tenant_id
  sku_name                   = "standard"
  soft_delete_retention_days = 7
  purge_protection_enabled   = false
  access_policy {   # you (eax-cloud secret show and set)
    tenant_id          = data.azurerm_client_config.me.tenant_id
    object_id          = data.azurerm_client_config.me.object_id
    secret_permissions = ["Get", "List", "Set", "Delete", "Recover", "Purge"]
  }
  access_policy {   # the containers: read only
    tenant_id          = data.azurerm_client_config.me.tenant_id
    object_id          = azurerm_user_assigned_identity.apps.principal_id
    secret_permissions = ["Get"]
  }
}

resource "azurerm_key_vault_secret" "s" {
  for_each     = local.secret_values
  name         = local.kv_name[each.key]
  value        = each.value
  key_vault_id = azurerm_key_vault.eax.id
}

# ---------------------------------------------------------------- the database (PostgreSQL, flexible server)
resource "azurerm_postgresql_flexible_server" "eax" {
  name                          = "${var.name}-db"
  resource_group_name           = azurerm_resource_group.eax.name
  location                      = var.location
  version                       = var.db_version
  sku_name                      = var.db_sku
  storage_mb                    = var.db_storage_mb
  auto_grow_enabled             = true
  backup_retention_days         = var.backup_days > 35 ? 35 : var.backup_days
  geo_redundant_backup_enabled  = var.db_geo_backup
  delegated_subnet_id           = azurerm_subnet.db.id
  private_dns_zone_id           = azurerm_private_dns_zone.db.id
  public_network_access_enabled = false
  administrator_login           = "eaxmaster"
  administrator_password        = random_password.s["EAX_CLOUD_DB_MASTER_PASSWORD"].result
  zone                          = "1"
  depends_on                    = [azurerm_private_dns_zone_virtual_network_link.db]
  lifecycle { prevent_destroy = false }
}

# the extensions EA Explorer uses (deploy/external-db/prepare.sql), and plain connections inside the network (Keycloak's
# has no TLS of its own, as on a server with its own PostgreSQL, D750)
resource "azurerm_postgresql_flexible_server_configuration" "extensions" {
  name      = "azure.extensions"
  server_id = azurerm_postgresql_flexible_server.eax.id
  value     = "PGCRYPTO,PG_TRGM,AMCHECK"
}

resource "azurerm_postgresql_flexible_server_configuration" "tls" {
  name      = "require_secure_transport"
  server_id = azurerm_postgresql_flexible_server.eax.id
  value     = "OFF"
}

# ---------------------------------------------------------------- the files (one share, a folder per compose volume)
resource "azurerm_storage_account" "eax" {
  name                            = "st${local.short}${substr(md5(azurerm_resource_group.eax.id), 0, 6)}"
  resource_group_name             = azurerm_resource_group.eax.name
  location                        = var.location
  account_tier                    = "Standard"
  account_replication_type        = var.storage_replication
  min_tls_version                 = "TLS1_2"
  allow_nested_items_to_be_public = false
}

resource "azurerm_storage_share" "eax" {
  name               = "eax"
  storage_account_id = azurerm_storage_account.eax.id
  quota              = var.share_gb
}

# ---------------------------------------------------------------- the logs and the containers' environment
resource "azurerm_log_analytics_workspace" "eax" {
  name                = var.name
  location            = var.location
  resource_group_name = azurerm_resource_group.eax.name
  sku                 = "PerGB2018"
  retention_in_days   = var.log_days
}

resource "azurerm_container_app_environment" "eax" {
  name                       = var.name
  location                   = var.location
  resource_group_name        = azurerm_resource_group.eax.name
  log_analytics_workspace_id = azurerm_log_analytics_workspace.eax.id
  infrastructure_subnet_id   = azurerm_subnet.apps.id
  workload_profile {
    name                  = "Consumption"
    workload_profile_type = "Consumption"
  }
}

resource "azurerm_container_app_environment_storage" "eax" {
  name                         = "eax"
  container_app_environment_id = azurerm_container_app_environment.eax.id
  account_name                 = azurerm_storage_account.eax.name
  share_name                   = azurerm_storage_share.eax.name
  access_key                   = azurerm_storage_account.eax.primary_access_key
  access_mode                  = "ReadWrite"
}

# ---------------------------------------------------------------- the containers (apps), and the one-off jobs
resource "azurerm_container_app" "s" {
  for_each                     = local.services
  name                         = each.key
  container_app_environment_id = azurerm_container_app_environment.eax.id
  resource_group_name          = azurerm_resource_group.eax.name
  revision_mode                = "Single"
  workload_profile_name        = "Consumption"

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.apps.id]
  }

  dynamic "secret" {
    for_each = toset(local.wanted[each.key])
    content {
      name                = local.app_name[secret.value]
      key_vault_secret_id = "${azurerm_key_vault.eax.vault_uri}secrets/${local.kv_name[secret.value]}"
      identity            = azurerm_user_assigned_identity.apps.id
    }
  }

  # the front door and Jenkins: from the internet over https (your domain is bound by eax-cloud); the others: inside
  # the environment only, each at its compose name and port (keycloak, drawio and dms at the ports Azure gives them)
  dynamic "ingress" {
    for_each = length(each.value.ports) > 0 ? [1] : []
    content {
      external_enabled           = contains(["proxy", "jenkins"], each.key)
      transport                  = contains(["proxy", "jenkins"], each.key) ? "http" : "tcp"
      target_port                = each.value.ports[0]
      exposed_port               = contains(["proxy", "jenkins"], each.key) ? null : each.value.azure_ports[tostring(each.value.ports[0])]
      allow_insecure_connections = false
      traffic_weight {
        latest_revision = true
        percentage      = 100
      }
      dynamic "ip_security_restriction" {
        for_each = contains(["proxy", "jenkins"], each.key) && var.allowed_cidrs != ["0.0.0.0/0"] ? var.allowed_cidrs : []
        content {
          name             = "allowed-${ip_security_restriction.key}"
          action           = "Allow"
          ip_address_range = ip_security_restriction.value
        }
      }
    }
  }

  template {
    min_replicas = var.started ? 1 : 0
    max_replicas = 1   # one copy each, as compose runs them

    dynamic "init_container" {
      for_each = length(each.value.secrets) > 0 ? [1] : []
      content {
        name    = "secrets-init"
        image   = local.init
        cpu     = 0.25
        memory  = "0.5Gi"
        command = ["python", "-c", "import os\nfor k in os.environ['EAX_SECRET_NAMES'].split(','):\n    p = '/run/secrets/' + k\n    open(p, 'w').write(os.environ.get(k, ''))\n    os.chmod(p, 0o444)\n"]
        env {
          name  = "EAX_SECRET_NAMES"
          value = join(",", each.value.secrets)
        }
        dynamic "env" {
          for_each = toset(local.wanted[each.key])
          content {
            name        = env.value
            secret_name = local.app_name[env.value]
          }
        }
        volume_mounts {
          name = "secrets"
          path = "/run/secrets"
        }
      }
    }

    container {
      name    = each.key
      image   = each.value.image
      cpu     = each.value.azure_cpu
      memory  = each.value.azure_memory
      command = each.value.entrypoint
      args    = each.value.command
      dynamic "env" {
        for_each = each.value.env
        content {
          name  = env.key
          value = env.value
        }
      }
      dynamic "volume_mounts" {
        for_each = { for i, m in each.value.mounts : i => m }
        content {
          name     = "share"
          path     = volume_mounts.value.target
          sub_path = volume_mounts.value.path
        }
      }
      dynamic "volume_mounts" {
        for_each = length(each.value.secrets) > 0 ? [1] : []
        content {
          name = "secrets"
          path = "/run/secrets"
        }
      }
      dynamic "tcp_probe" {   # Container Apps probes HTTP or TCP only: the port answering
        for_each = length(each.value.ports) > 0 ? [1] : []
        content {
          transport               = "TCP"
          port                    = each.value.ports[0]
          initial_delay           = 60
          interval_seconds        = 15
          failure_count_threshold = 10
        }
      }
    }

    dynamic "volume" {
      for_each = length(each.value.mounts) > 0 ? [1] : []
      content {
        name          = "share"
        storage_type  = "AzureFile"
        storage_name  = azurerm_container_app_environment_storage.eax.name
        mount_options = "dir_mode=0777,file_mode=0777,uid=1000,gid=1000,mfsymlinks,nobrl,cache=strict"
      }
    }
    dynamic "volume" {
      for_each = length(each.value.secrets) > 0 ? [1] : []
      content {
        name         = "secrets"
        storage_type = "EmptyDir"   # the passwords' files live only while the container runs
      }
    }
  }

  depends_on = [azurerm_key_vault_secret.s, azurerm_postgresql_flexible_server_configuration.tls]
}

resource "azurerm_container_app_job" "j" {
  for_each                     = local.jobs
  name                         = "job-${each.key}"
  location                     = var.location
  container_app_environment_id = azurerm_container_app_environment.eax.id
  resource_group_name          = azurerm_resource_group.eax.name
  workload_profile_name        = "Consumption"
  replica_timeout_in_seconds   = each.key == "selftest" ? 10800 : 3600
  replica_retry_limit          = 0

  manual_trigger_config {   # started by eax-cloud, to its end
    parallelism              = 1
    replica_completion_count = 1
  }

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.apps.id]
  }

  dynamic "secret" {
    for_each = toset(local.wanted[each.key])
    content {
      name                = local.app_name[secret.value]
      key_vault_secret_id = "${azurerm_key_vault.eax.vault_uri}secrets/${local.kv_name[secret.value]}"
      identity            = azurerm_user_assigned_identity.apps.id
    }
  }

  template {
    dynamic "init_container" {
      for_each = length(each.value.secrets) > 0 ? [1] : []
      content {
        name    = "secrets-init"
        image   = local.init
        cpu     = 0.25
        memory  = "0.5Gi"
        command = ["python", "-c", "import os\nfor k in os.environ['EAX_SECRET_NAMES'].split(','):\n    p = '/run/secrets/' + k\n    open(p, 'w').write(os.environ.get(k, ''))\n    os.chmod(p, 0o444)\n"]
        env {
          name  = "EAX_SECRET_NAMES"
          value = join(",", each.value.secrets)
        }
        dynamic "env" {
          for_each = toset(local.wanted[each.key])
          content {
            name        = env.value
            secret_name = local.app_name[env.value]
          }
        }
        volume_mounts {
          name = "secrets"
          path = "/run/secrets"
        }
      }
    }
    container {
      name    = each.key
      image   = each.value.image
      cpu     = each.value.azure_cpu
      memory  = each.value.azure_memory
      command = each.value.entrypoint
      args    = each.value.command
      dynamic "env" {
        for_each = each.value.env
        content {
          name  = env.key
          value = env.value
        }
      }
      dynamic "volume_mounts" {
        for_each = { for i, m in each.value.mounts : i => m }
        content {
          name     = "share"
          path     = volume_mounts.value.target
          sub_path = volume_mounts.value.path == "" ? null : volume_mounts.value.path
        }
      }
      dynamic "volume_mounts" {
        for_each = length(each.value.secrets) > 0 ? [1] : []
        content {
          name = "secrets"
          path = "/run/secrets"
        }
      }
    }
    dynamic "volume" {
      for_each = length(each.value.mounts) > 0 ? [1] : []
      content {
        name          = "share"
        storage_type  = "AzureFile"
        storage_name  = azurerm_container_app_environment_storage.eax.name
        mount_options = "dir_mode=0777,file_mode=0777,uid=1000,gid=1000,mfsymlinks,nobrl,cache=strict"
      }
    }
    dynamic "volume" {
      for_each = length(each.value.secrets) > 0 ? [1] : []
      content {
        name         = "secrets"
        storage_type = "EmptyDir"
      }
    }
  }

  depends_on = [azurerm_key_vault_secret.s]
}

# ---------------------------------------------------------------- the cloud's backups of the files (the database keeps its own)
resource "azurerm_recovery_services_vault" "eax" {
  name                = "${var.name}-backup"
  location            = var.location
  resource_group_name = azurerm_resource_group.eax.name
  sku                 = "Standard"
  soft_delete_enabled = true
}

resource "azurerm_backup_policy_file_share" "daily" {
  name                = "daily"
  resource_group_name = azurerm_resource_group.eax.name
  recovery_vault_name = azurerm_recovery_services_vault.eax.name
  backup {
    frequency = "Daily"
    time      = "03:00"
  }
  retention_daily { count = var.backup_days }
}

resource "azurerm_backup_container_storage_account" "eax" {
  resource_group_name = azurerm_resource_group.eax.name
  recovery_vault_name = azurerm_recovery_services_vault.eax.name
  storage_account_id  = azurerm_storage_account.eax.id
}

resource "azurerm_backup_protected_file_share" "eax" {
  resource_group_name       = azurerm_resource_group.eax.name
  recovery_vault_name       = azurerm_recovery_services_vault.eax.name
  source_storage_account_id = azurerm_backup_container_storage_account.eax.storage_account_id
  source_file_share_name    = azurerm_storage_share.eax.name
  backup_policy_id          = azurerm_backup_policy_file_share.daily.id
}
