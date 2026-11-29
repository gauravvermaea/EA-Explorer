# EA Explorer on AWS as native containers (Release 14.10, D991, D993, D995): ECS on Fargate, RDS for PostgreSQL, EFS
# for the files, Secrets Manager for every password and key, an Application Load Balancer with your domain's ACM
# certificate, CloudWatch for the logs, AWS Backup for the database and the files.
#
# Run by ./eax-cloud (cloud/eax_cloud.py), never by hand: it writes rendered.json (every container, made from
# docker-compose.yml by tools/cloud_spec.py) and the variables, and runs the one-off jobs between the steps.
# The same containers as on a laptop or server; nothing of EA Explorer is changed for the cloud.

terraform {
  required_version = ">= 1.6"
  required_providers {
    aws    = { source = "hashicorp/aws", version = "~> 5.70" }
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
  backend "local" {}   # the path is given by eax-cloud: work/cloud/aws/terraform.tfstate (it holds the passwords)
}

provider "aws" {
  region = var.region
  default_tags { tags = { "eaexplorer:installation" = var.name, "eaexplorer:managed-by" = "eax-cloud" } }
}

locals {
  spec      = jsondecode(file(var.rendered_file))
  all       = local.spec.services
  services  = { for k, v in local.all : k => v if v.kind == "service" }
  jobs      = { for k, v in local.all : k => v if v.kind == "job" }
  internal  = "eax.internal"
  init      = local.all["api"].image          # writes the passwords into /run/secrets before a container starts
  volume    = { for p in local.spec.share : p => (p == "" ? "share-root" : replace(p, "/", "-")) }
  generated = [for n, k in local.spec.secrets : n if k == "generate"]
  hosts     = local.spec.hosts
  # each password and key: made here, the same as another, or empty (set your own: eax-cloud secret set NAME)
  secret_values = { for n, k in local.spec.secrets : n => (
    k == "generate" ? random_password.s[n].result :
    startswith(k, "same:") ? random_password.s[trimprefix(k, "same:")].result : ""
  ) }
}

data "aws_availability_zones" "here" { state = "available" }

# ---------------------------------------------------------------- the network
resource "aws_vpc" "eax" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = var.name }
}

# the search domain: a container finds another by its compose name (api, db, keycloak) as it does on a laptop
resource "aws_vpc_dhcp_options" "eax" {
  domain_name         = local.internal
  domain_name_servers = ["AmazonProvidedDNS"]
  tags                = { Name = var.name }
}

resource "aws_vpc_dhcp_options_association" "eax" {
  vpc_id          = aws_vpc.eax.id
  dhcp_options_id = aws_vpc_dhcp_options.eax.id
}

resource "aws_internet_gateway" "eax" { vpc_id = aws_vpc.eax.id }

resource "aws_subnet" "public" {
  count                   = 2
  vpc_id                  = aws_vpc.eax.id
  cidr_block              = cidrsubnet(var.vpc_cidr, 8, count.index)
  availability_zone       = data.aws_availability_zones.here.names[count.index]
  map_public_ip_on_launch = false
  tags                    = { Name = "${var.name}-public-${count.index}" }
}

resource "aws_subnet" "private" {
  count             = 2
  vpc_id            = aws_vpc.eax.id
  cidr_block        = cidrsubnet(var.vpc_cidr, 8, 10 + count.index)
  availability_zone = data.aws_availability_zones.here.names[count.index]
  tags              = { Name = "${var.name}-private-${count.index}" }
}

resource "aws_eip" "nat" { domain = "vpc" }

resource "aws_nat_gateway" "eax" {
  allocation_id = aws_eip.nat.id
  subnet_id     = aws_subnet.public[0].id
  depends_on    = [aws_internet_gateway.eax]
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.eax.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.eax.id
  }
}

resource "aws_route_table" "private" {
  vpc_id = aws_vpc.eax.id
  route {
    cidr_block     = "0.0.0.0/0"
    nat_gateway_id = aws_nat_gateway.eax.id    # images and the deploy repository are fetched from the internet
  }
}

resource "aws_route_table_association" "public" {
  count          = 2
  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table_association" "private" {
  count          = 2
  subnet_id      = aws_subnet.private[count.index].id
  route_table_id = aws_route_table.private.id
}

resource "aws_security_group" "alb" {
  name   = "${var.name}-alb"
  vpc_id = aws_vpc.eax.id
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = var.allowed_cidrs
  }
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = var.allowed_cidrs
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_security_group" "tasks" {
  name   = "${var.name}-tasks"
  vpc_id = aws_vpc.eax.id
  ingress {   # the containers reach each other, as on compose's networks
    from_port = 0
    to_port   = 0
    protocol  = "-1"
    self      = true
  }
  ingress {   # the load balancer reaches the front door and Jenkins
    from_port       = 8080
    to_port         = 8080
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_security_group" "data" {
  name   = "${var.name}-data"
  vpc_id = aws_vpc.eax.id
  ingress {
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.tasks.id]
  }
  ingress {
    from_port       = 2049
    to_port         = 2049
    protocol        = "tcp"
    security_groups = [aws_security_group.tasks.id]
  }
}

# every container by its compose name: web.eax.internal, api.eax.internal ...
resource "aws_service_discovery_private_dns_namespace" "eax" {
  name = local.internal
  vpc  = aws_vpc.eax.id
}

resource "aws_service_discovery_service" "svc" {
  for_each = { for k, v in local.services : k => v if length(v.ports) > 0 }
  name     = each.key
  dns_config {
    namespace_id   = aws_service_discovery_private_dns_namespace.eax.id
    routing_policy = "MULTIVALUE"
    dns_records {
      ttl  = 10
      type = "A"
    }
  }
  health_check_custom_config { failure_threshold = 1 }
}

# ---------------------------------------------------------------- the passwords and keys
resource "random_password" "s" {
  for_each = toset(local.generated)
  length   = 32
  special  = false   # letters and digits: safe in a URL and a shell, so the URL-encoded copies are the same
}

resource "aws_secretsmanager_secret" "eax" {
  name                    = "${var.name}/secrets"
  recovery_window_in_days = 7
}

resource "aws_secretsmanager_secret_version" "eax" {
  secret_id     = aws_secretsmanager_secret.eax.id
  secret_string = jsonencode(local.secret_values)
}

# the ones you set yourself (eax-cloud secret set NAME) are kept apart, never overwritten by Terraform
data "aws_secretsmanager_secret" "own" {
  count = length(var.set_secrets) > 0 ? 1 : 0
  name  = "${var.name}/own"
}

# ---------------------------------------------------------------- the database (PostgreSQL, managed)
resource "aws_db_subnet_group" "eax" {
  name       = var.name
  subnet_ids = aws_subnet.private[*].id
}

resource "aws_db_parameter_group" "eax" {
  name   = var.name
  family = "postgres${var.db_version}"
  # inside the VPC only; Keycloak's connection has no TLS of its own (as on a server with its own PostgreSQL, D750)
  parameter {
    name  = "rds.force_ssl"
    value = "0"
  }
}

resource "aws_db_instance" "eax" {
  identifier                 = var.name
  engine                     = "postgres"
  engine_version             = var.db_version
  instance_class             = var.db_class
  allocated_storage          = var.db_storage_gb
  max_allocated_storage      = var.db_storage_gb * 10
  storage_type               = "gp3"
  storage_encrypted          = true
  username                   = "eaxmaster"
  password                   = random_password.s["EAX_CLOUD_DB_MASTER_PASSWORD"].result
  db_subnet_group_name       = aws_db_subnet_group.eax.name
  parameter_group_name       = aws_db_parameter_group.eax.name
  vpc_security_group_ids     = [aws_security_group.data.id]
  multi_az                   = var.db_multi_az
  backup_retention_period    = 14
  backup_window              = "01:00-02:00"
  maintenance_window         = "sun:02:30-sun:03:30"
  auto_minor_version_upgrade = true
  deletion_protection        = var.deletion_protection
  skip_final_snapshot        = false
  final_snapshot_identifier  = "${var.name}-final"
  copy_tags_to_snapshot      = true
}

# ---------------------------------------------------------------- the files (one share, a folder per compose volume)
resource "aws_efs_file_system" "eax" {
  encrypted        = true
  throughput_mode  = "elastic"
  performance_mode = "generalPurpose"
  tags             = { Name = var.name }
}

resource "aws_efs_mount_target" "eax" {
  count           = 2
  file_system_id  = aws_efs_file_system.eax.id
  subnet_id       = aws_subnet.private[count.index].id
  security_groups = [aws_security_group.data.id]
}

# ---------------------------------------------------------------- the cloud's backups (EA Explorer's own run beside)
resource "aws_backup_vault" "eax" { name = var.name }

resource "aws_backup_plan" "eax" {
  name = var.name
  rule {
    rule_name         = "daily"
    target_vault_name = aws_backup_vault.eax.name
    schedule          = "cron(0 3 * * ? *)"
    lifecycle { delete_after = var.backup_days }
  }
}

resource "aws_iam_role" "backup" {
  name               = "${var.name}-backup"
  assume_role_policy = jsonencode({ Version = "2012-10-17", Statement = [{ Effect = "Allow", Action = "sts:AssumeRole", Principal = { Service = "backup.amazonaws.com" } }] })
}

resource "aws_iam_role_policy_attachment" "backup" {
  role       = aws_iam_role.backup.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSBackupServiceRolePolicyForBackup"
}

resource "aws_backup_selection" "eax" {
  name         = var.name
  plan_id      = aws_backup_plan.eax.id
  iam_role_arn = aws_iam_role.backup.arn
  resources    = [aws_db_instance.eax.arn, aws_efs_file_system.eax.arn]
}

# ---------------------------------------------------------------- the containers
resource "aws_cloudwatch_log_group" "eax" {
  name              = "/eax/${var.name}"
  retention_in_days = var.log_days
}

resource "aws_ecs_cluster" "eax" {
  name = var.name
  setting {
    name  = "containerInsights"
    value = "enabled"
  }
}

resource "aws_iam_role" "execution" {
  name               = "${var.name}-execution"
  assume_role_policy = jsonencode({ Version = "2012-10-17", Statement = [{ Effect = "Allow", Action = "sts:AssumeRole", Principal = { Service = "ecs-tasks.amazonaws.com" } }] })
}

resource "aws_iam_role_policy_attachment" "execution" {
  role       = aws_iam_role.execution.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}

resource "aws_iam_role_policy" "secrets" {
  name = "secrets"
  role = aws_iam_role.execution.id
  policy = jsonencode({ Version = "2012-10-17", Statement = [{
    Effect   = "Allow", Action = ["secretsmanager:GetSecretValue"],
    Resource = concat([aws_secretsmanager_secret.eax.arn], [for o in data.aws_secretsmanager_secret.own : o.arn])
  }] })
}

resource "aws_iam_role" "task" {   # what the containers themselves may do in AWS: nothing
  name               = "${var.name}-task"
  assume_role_policy = jsonencode({ Version = "2012-10-17", Statement = [{ Effect = "Allow", Action = "sts:AssumeRole", Principal = { Service = "ecs-tasks.amazonaws.com" } }] })
}

locals {
  logging = { for k, v in local.all : k => {
    logDriver = "awslogs"
    options   = { "awslogs-group" = aws_cloudwatch_log_group.eax.name, "awslogs-region" = var.region, "awslogs-stream-prefix" = k }
  } }
  # where each password comes from: the ones you set yourself, else the ones made here (empty ones: nowhere)
  secret_refs = { for k, v in local.all : k => [for s in v.secrets : {
    name      = s
    valueFrom = contains(var.set_secrets, s) ? "${data.aws_secretsmanager_secret.own[0].arn}:${s}::" : "${aws_secretsmanager_secret.eax.arn}:${s}::"
  } if contains(var.set_secrets, s) || local.spec.secrets[s] != "empty"] }
  containers = { for k, v in local.all : k => concat(
    length(v.secrets) == 0 ? [] : [{
      name        = "secrets-init"
      image       = local.init
      essential   = false
      user        = "0"
      entryPoint  = ["python", "-c"]
      command     = ["import os\nfor k in os.environ['EAX_SECRET_NAMES'].split(','):\n    p = '/run/secrets/' + k\n    open(p, 'w').write(os.environ.get(k, ''))\n    os.chmod(p, 0o444)\n"]
      environment = [{ name = "EAX_SECRET_NAMES", value = join(",", v.secrets) }]
      secrets     = local.secret_refs[k]
      mountPoints = [{ sourceVolume = "secrets", containerPath = "/run/secrets", readOnly = false }]
      logConfiguration = local.logging[k]
    }],
    [merge(
      {
        name             = k
        image            = v.image
        essential        = true
        environment      = [for ek, ev in v.env : { name = ek, value = ev }]
        portMappings     = [for p in v.ports : { containerPort = p, protocol = "tcp" }]
        mountPoints      = concat([for m in v.mounts : { sourceVolume = local.volume[m.path], containerPath = m.target, readOnly = m.ro }],
                           length(v.secrets) == 0 ? [] : [{ sourceVolume = "secrets", containerPath = "/run/secrets", readOnly = true }])
        dependsOn        = length(v.secrets) == 0 ? [] : [{ containerName = "secrets-init", condition = "SUCCESS" }]
        logConfiguration = local.logging[k]
        stopTimeout      = 120
      },
      v.entrypoint == null ? {} : { entryPoint = v.entrypoint },
      v.command == null ? {} : { command = v.command },
      v.user == null ? {} : { user = v.user },
      v.health == null ? {} : { healthCheck = { command = v.health, interval = 15, timeout = 5, retries = 10, startPeriod = 180 } },
    )]
  ) }
}

resource "aws_ecs_task_definition" "t" {
  for_each                 = local.all
  family                   = "${var.name}-${each.key}"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = each.value.cpu
  memory                   = each.value.memory
  execution_role_arn       = aws_iam_role.execution.arn
  task_role_arn            = aws_iam_role.task.arn
  runtime_platform {
    operating_system_family = "LINUX"
    cpu_architecture        = var.arm ? "ARM64" : "X86_64"
  }
  container_definitions = jsonencode(local.containers[each.key])
  volume { name = "secrets" }   # Fargate's own storage: the passwords' files live only while the task runs
  dynamic "volume" {
    for_each = toset([for m in each.value.mounts : m.path])
    content {
      name = local.volume[volume.value]
      efs_volume_configuration {
        file_system_id     = aws_efs_file_system.eax.id
        root_directory     = "/${volume.value}"
        transit_encryption = "ENABLED"
      }
    }
  }
  depends_on = [aws_efs_mount_target.eax]
}

resource "aws_ecs_service" "s" {
  for_each                           = local.services
  name                               = each.key
  cluster                            = aws_ecs_cluster.eax.id
  task_definition                    = aws_ecs_task_definition.t[each.key].arn
  desired_count                      = var.started ? 1 : 0   # eax-cloud starts them after the setup job
  launch_type                        = "FARGATE"
  deployment_minimum_healthy_percent = 0     # one copy each: the old one stops before the new one starts (the API's migrations)
  deployment_maximum_percent         = 100
  health_check_grace_period_seconds  = contains(["proxy", "jenkins"], each.key) ? 600 : null
  network_configuration {
    subnets         = aws_subnet.private[*].id
    security_groups = [aws_security_group.tasks.id]
  }
  dynamic "service_registries" {
    for_each = length(each.value.ports) > 0 ? [1] : []
    content { registry_arn = aws_service_discovery_service.svc[each.key].arn }
  }
  dynamic "load_balancer" {
    for_each = contains(["proxy", "jenkins"], each.key) ? [1] : []
    content {
      target_group_arn = each.key == "proxy" ? aws_lb_target_group.proxy.arn : aws_lb_target_group.jenkins[0].arn
      container_name   = each.key
      container_port   = 8080
    }
  }
  depends_on = [aws_lb_listener.http]
}

# ---------------------------------------------------------------- the front door: your domain, AWS's certificate
resource "aws_lb" "eax" {
  name               = var.name
  load_balancer_type = "application"
  subnets            = aws_subnet.public[*].id
  security_groups    = [aws_security_group.alb.id]
  idle_timeout       = 300   # long uploads and the terminal
  drop_invalid_header_fields = true
}

resource "aws_lb_target_group" "proxy" {
  name        = "${var.name}-proxy"
  port        = 8080
  protocol    = "HTTP"
  target_type = "ip"
  vpc_id      = aws_vpc.eax.id
  health_check {
    path    = "/api/health"
    matcher = "200-399,503"   # 503: the maintenance page (D230) is still the front door answering
  }
  deregistration_delay = 30
}

resource "aws_lb_target_group" "jenkins" {
  count       = var.with_jenkins ? 1 : 0
  name        = "${var.name}-jenkins"
  port        = 8080
  protocol    = "HTTP"
  target_type = "ip"
  vpc_id      = aws_vpc.eax.id
  health_check {
    path    = "/login"
    matcher = "200-399"
  }
}

resource "aws_acm_certificate" "eax" {
  domain_name               = var.domain
  subject_alternative_names = [for h in local.hosts : h if h != var.domain]
  validation_method         = "DNS"
  lifecycle { create_before_destroy = true }
}

resource "aws_acm_certificate_validation" "eax" {
  count           = var.domain_ready ? 1 : 0   # after you added the records eax-cloud dns shows
  certificate_arn = aws_acm_certificate.eax.arn
}

resource "aws_lb_listener" "http" {
  load_balancer_arn = aws_lb.eax.arn
  port              = 80
  protocol          = "HTTP"
  default_action {
    type = "redirect"
    redirect {
      port        = "443"
      protocol    = "HTTPS"
      status_code = "HTTP_301"
    }
  }
}

resource "aws_lb_listener" "https" {
  count             = var.domain_ready ? 1 : 0
  load_balancer_arn = aws_lb.eax.arn
  port              = 443
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-TLS13-1-2-2021-06"
  certificate_arn   = aws_acm_certificate_validation.eax[0].certificate_arn
  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.proxy.arn
  }
}

resource "aws_lb_listener_rule" "jenkins" {
  count        = var.with_jenkins && var.domain_ready ? 1 : 0
  listener_arn = aws_lb_listener.https[0].arn
  priority     = 10
  action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.jenkins[0].arn
  }
  condition {
    host_header { values = ["jenkins.${var.domain}"] }
  }
}
