$ErrorActionPreference = "Stop"
$KitRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 (Join-Path $KitRoot "uninstall.py") @args
} else {
    & python (Join-Path $KitRoot "uninstall.py") @args
}
exit $LASTEXITCODE
