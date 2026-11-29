# What eax-cloud reads after each step (terraform output -json). No password is an output.

output "region" { value = var.region }
output "cluster" { value = aws_ecs_cluster.eax.name }
output "private_subnets" { value = aws_subnet.private[*].id }
output "tasks_sg" { value = aws_security_group.tasks.id }
output "jobs" { value = { for k, v in local.jobs : k => aws_ecs_task_definition.t[k].family } }
output "services" { value = { for k, v in local.services : k => aws_ecs_service.s[k].name } }
output "log_group" { value = aws_cloudwatch_log_group.eax.name }
output "alb_dns" { value = aws_lb.eax.dns_name }
output "db_host" { value = aws_db_instance.eax.address }
output "db_id" { value = aws_db_instance.eax.identifier }
output "secret_arn" { value = aws_secretsmanager_secret.eax.arn }
output "own_secret_name" { value = "${var.name}/own" }
output "efs_id" { value = aws_efs_file_system.eax.id }
output "backup_vault" { value = aws_backup_vault.eax.name }

# the records that prove the domain is yours, for AWS's certificate
output "cert_validation" {
  value = [for o in aws_acm_certificate.eax.domain_validation_options : {
    name = o.resource_record_name, type = o.resource_record_type, value = o.resource_record_value
  }]
}
