#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/.." && pwd)"
source_dir="$repo_root/terraform"
validation_dir="$(mktemp -d)"
trap 'rm -rf "$validation_dir"' EXIT
unset TF_DATA_DIR TF_CLI_ARGS TF_CLI_ARGS_fmt TF_CLI_ARGS_init TF_CLI_ARGS_validate
unset TF_PLUGIN_CACHE_DIR TF_PLUGIN_CACHE_MAY_BREAK_DEPENDENCY_LOCK_FILE
export TF_CLI_CONFIG_FILE="$validation_dir/terraform.rc"
cat > "$TF_CLI_CONFIG_FILE" <<'HCL'
provider_installation {
  direct {}
}
HCL
export AWS_EC2_METADATA_DISABLED=true TF_IN_AUTOMATION=true

printf '%s\n' "Checking Terraform formatting"
terraform -chdir="$source_dir" fmt -check -recursive -no-color

cp "$source_dir"/*.tf "$source_dir/.terraform.lock.hcl" "$validation_dir/"
cp -R "$source_dir/modules" "$validation_dir/modules"

# The configuration hashes the layer archive even during validation.
# An empty ZIP is sufficient to exercise Terraform without packaging or Docker.
mkdir "$validation_dir/builds"
"${PYTHON:-python3}" - "$validation_dir/builds/python.zip" <<'PY'
import sys
from zipfile import ZipFile

with ZipFile(sys.argv[1], "w"):
    pass
PY

init_flags=(-backend=false -input=false -lockfile=readonly -no-color)
if [[ -n "${SELF_GROWTH_TF_CACHE:-}" ]]; then
    cache="$(cd "$SELF_GROWTH_TF_CACHE" && pwd)"
    mkdir "$validation_dir/.terraform"
    cp -R "$cache/modules" "$validation_dir/.terraform/modules"
    init_flags+=(-get=false "-plugin-dir=$cache/providers")
fi
printf '%s\n' "Initializing Terraform with the backend disabled and the lock file read-only"
terraform -chdir="$validation_dir" init "${init_flags[@]}"
printf '%s\n' "Validating Terraform configuration and provider schemas"
terraform -chdir="$validation_dir" validate -no-color
