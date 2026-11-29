# What eax-cloud reads after each step (terraform output -json). No password is an output.

output "resource_group" { value = azurerm_resource_group.eax.name }
output "environment" { value = azurerm_container_app_environment.eax.name }
output "environment_domain" { value = azurerm_container_app_environment.eax.default_domain }
output "verification_id" { value = azurerm_container_app_environment.eax.custom_domain_verification_id }
output "proxy_app" { value = azurerm_container_app.s["proxy"].name }
output "proxy_fqdn" { value = azurerm_container_app.s["proxy"].ingress[0].fqdn }
output "jenkins_app" { value = var.with_jenkins ? azurerm_container_app.s["jenkins"].name : "" }
output "jenkins_fqdn" { value = var.with_jenkins ? azurerm_container_app.s["jenkins"].ingress[0].fqdn : "" }
output "apps" { value = { for k, v in local.services : k => azurerm_container_app.s[k].name } }
output "jobs" { value = { for k, v in local.jobs : k => azurerm_container_app_job.j[k].name } }
output "job_images" { value = { for k, v in local.jobs : k => v.image } }
output "db_host" { value = azurerm_postgresql_flexible_server.eax.fqdn }
output "db_server" { value = azurerm_postgresql_flexible_server.eax.name }
output "key_vault" { value = azurerm_key_vault.eax.name }
output "storage_account" { value = azurerm_storage_account.eax.name }
output "backup_vault" { value = azurerm_recovery_services_vault.eax.name }
