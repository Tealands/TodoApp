$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$launcher = Join-Path $root "launch_todo.pyw"
$icon = Join-Path $root "assets\desktop.ico"

if (-not (Test-Path -LiteralPath $launcher -PathType Leaf)) {
    throw "Launcher not found: $launcher"
}
if (-not (Test-Path -LiteralPath $icon -PathType Leaf)) {
    throw "Icon not found: $icon"
}

$shortcutPath = Join-Path $root "TodoApp.lnk"
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $launcher
$shortcut.Arguments = ""
$shortcut.WorkingDirectory = ""
$shortcut.IconLocation = "$icon,0"
$shortcut.Description = "Launch TodoApp"
$shortcut.Save()
Write-Host "Created: $shortcutPath"
