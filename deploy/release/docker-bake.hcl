# The images EA Explorer publishes (Release 14.8.1, D973; eax, D976): built by `docker buildx bake` from the published workflow
# (.github/workflows/publish-images.yml) when a release is tagged, for Intel/AMD only (no ARM: D1091), and pushed to Docker Hub and
# GitHub's registry. Only our own images are here; PostgreSQL, Valkey, nginx, Keycloak, Mayan, k6 and SonarQube are used
# as their makers publish them (docs/images.md says which version of each, and what we change in ours).
#
# api, library and testrunner are published with what an installation would otherwise read from this repository's
# folders (the docs, the help, the release notes, the templates, the test data; docker-compose.yml mounts them on a
# developer's machine): their base is built from the service's own Dockerfile, then deploy/release/<image>.Dockerfile
# adds those files, its <image>.Dockerfile.dockerignore letting only them in. A local build (eax up) is unchanged.
#
#   docker buildx bake -f deploy/release/docker-bake.hcl                     # build every image here (no push)
#   VERSION=14.8.0 MINOR=14.8 docker buildx bake -f deploy/release/docker-bake.hcl --push
#   docker buildx bake -f deploy/release/docker-bake.hcl intel               # the eleven for Intel/AMD only (D1087)

variable "VERSION" { default = "dev" }
variable "MINOR" { default = "" }                 # 14.8 for 14.8.0: a tag that follows the newest patch
variable "LATEST" { default = "false" }           # "true": also tag latest (a release, not a test build)
variable "HUB" { default = "eaexplorer/" }        # Docker Hub: <HUB><image>, e.g. eaexplorer/api or gauravvermaea/eaexplorer-api
variable "GHCR" { default = "" }                  # GitHub's registry, e.g. ghcr.io/gauravvermaea/eaexplorer- ("" leaves it out)
variable "PLATFORMS" { default = "linux/amd64" }   # Intel/AMD only (owner, 3 Dec 2026: "no we do not want ARM"; D1091)

function "tags" {
  params = [name]
  result = flatten([
    for prefix in compact([HUB, GHCR]) : compact([
      "${prefix}${name}:${VERSION}",
      MINOR != "" ? "${prefix}${name}:${MINOR}" : "",
      LATEST == "true" ? "${prefix}${name}:latest" : "",
    ])
  ])
}

group "default" {
  targets = ["api", "web", "backup", "library", "views", "ops", "drawio", "superset", "jenkins", "testrunner", "eax"]
}

target "_common" {
  platforms = split(",", PLATFORMS)
  labels = {
    "org.opencontainers.image.version"  = VERSION
    "org.opencontainers.image.licenses" = "AGPL-3.0-only"
    "org.opencontainers.image.source"   = "https://github.com/gauravvermaea/EA-Explorer"
    "org.opencontainers.image.documentation" = "https://github.com/gauravvermaea/EA-Explorer/blob/main/docs/images.md"
  }
}

# ---------------------------------------------------------------- the bases (not pushed)
target "api-base" {
  inherits = ["_common"]
  context  = "services/api"
}
target "library-base" {
  inherits = ["_common"]
  context  = "services/library"
}
target "testrunner-base" {
  inherits   = ["_common"]
  context    = "services/api"
  dockerfile = "Dockerfile.test"
}

# ---------------------------------------------------------------- what is published
target "api" {
  inherits   = ["_common"]
  context    = "."
  dockerfile = "deploy/release/api.Dockerfile"
  contexts   = { base = "target:api-base" }
  tags       = tags("api")
}
target "library" {
  inherits   = ["_common"]
  context    = "."
  dockerfile = "deploy/release/library.Dockerfile"
  contexts   = { base = "target:library-base" }
  tags       = tags("library")
}
target "testrunner" {
  inherits   = ["_common"]
  context    = "."
  dockerfile = "deploy/release/testrunner.Dockerfile"
  contexts   = { base = "target:testrunner-base" }
  tags       = tags("testrunner")
}
target "web" {
  inherits = ["_common"]
  context  = "services/web"
  tags     = tags("web")
}
target "backup" {
  inherits = ["_common"]
  context  = "services/backup"
  tags     = tags("backup")
}
target "views" {
  inherits = ["_common"]
  context  = "services/views"
  tags     = tags("views")
}
target "ops" {
  inherits = ["_common"]
  context  = "services/ops"
  tags     = tags("ops")
}
target "drawio" {
  inherits = ["_common"]
  context  = "deploy/drawio"
  tags     = tags("drawio")
}
target "superset" {
  inherits = ["_common"]
  context  = "deploy/superset"
  tags     = tags("superset")
}
target "jenkins" {
  inherits = ["_common"]
  context  = "deploy/jenkins"
  tags     = tags("jenkins")
}
# eax itself in a container (D976): a machine needs only Docker
target "eax" {
  inherits = ["_common"]
  context  = "deploy/eax"
  tags     = tags("eax")
}

# ---------------------------------------------------------------- Intel/AMD only (owner, 3 Dec 2026, 15:30: "Can we stop it and do
# it without ARM?"; D1087): the same eleven images and tags, built for linux/amd64 alone, which takes a fraction of the time
# (ARM is built on GitHub's Intel machines by emulation: the screens' npm install alone takes over an hour). Run by hand:
# Actions > Publish images > Run workflow, "Only these images": intel. A tagged release still builds both.
group "intel" {
  targets = ["api-intel", "web-intel", "backup-intel", "library-intel", "views-intel", "ops-intel", "drawio-intel", "superset-intel", "jenkins-intel", "testrunner-intel", "eax-intel"]
}
target "api-base-intel" {
  inherits  = ["api-base"]
  platforms = ["linux/amd64"]
}
target "library-base-intel" {
  inherits  = ["library-base"]
  platforms = ["linux/amd64"]
}
target "testrunner-base-intel" {
  inherits  = ["testrunner-base"]
  platforms = ["linux/amd64"]
}
target "api-intel" {
  inherits  = ["api"]
  platforms = ["linux/amd64"]
  contexts  = { base = "target:api-base-intel" }
}
target "web-intel" {
  inherits  = ["web"]
  platforms = ["linux/amd64"]
}
target "backup-intel" {
  inherits  = ["backup"]
  platforms = ["linux/amd64"]
}
target "library-intel" {
  inherits  = ["library"]
  platforms = ["linux/amd64"]
  contexts  = { base = "target:library-base-intel" }
}
target "views-intel" {
  inherits  = ["views"]
  platforms = ["linux/amd64"]
}
target "ops-intel" {
  inherits  = ["ops"]
  platforms = ["linux/amd64"]
}
target "drawio-intel" {
  inherits  = ["drawio"]
  platforms = ["linux/amd64"]
}
target "superset-intel" {
  inherits  = ["superset"]
  platforms = ["linux/amd64"]
}
target "jenkins-intel" {
  inherits  = ["jenkins"]
  platforms = ["linux/amd64"]
}
target "testrunner-intel" {
  inherits  = ["testrunner"]
  platforms = ["linux/amd64"]
  contexts  = { base = "target:testrunner-base-intel" }
}
target "eax-intel" {
  inherits  = ["eax"]
  platforms = ["linux/amd64"]
}
