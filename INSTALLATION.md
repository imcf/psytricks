# 🏗️ ResTricks Service Installation / Upgrade TL;DR ⏩

The commands below can be used to upgrade an existing installation of the
`ResTricksService` - for a *fresh* installation you'd also need to create the
target location and adjust the configuration in `restricks-server.xml` (see the
[README](README.md)).

## ⬇️ Fetch and extract the release

```PowerShell
# adjust the version and path variables to your preferences:
$PSyTricksTag = "v2.4.0"
$PSyTricksVersion = "2.4.0"
$TargetDir = "C:\ProgramData\PSyTricks"

# this one usually doesn't require changes:
$WinSwVersion = "WinSW.NET461-2.12.0"

$PSyTricksPkg = "psytricks-REST-${PSyTricksVersion}_${WinSwVersion}"
$PSyTricksZip = "${PSyTricksPkg}.zip"
$PSyTricksBaseDl = "https://github.com/imcf/psytricks/releases/download"
$PSyTricksUri = "${PSyTricksBaseDl}/${PSyTricksTag}/${PSyTricksZip}"

Set-Location "C:\Temp\"

Invoke-WebRequest -Uri $PSyTricksUri -OutFile $PSyTricksZip
Expand-Archive $PSyTricksZip -DestinationPath .
Set-Location $PSyTricksPkg
# when upgrading, simply remove the example config - for an initial installation
# move it to the target location and rename it to "restricks-server.xml":
Remove-Item restricks-server.example.xml
```

## 🔁 Replace the files

**All** files of the package need to be unblocked, not only the executable:
Windows marks downloaded files as coming from the internet, which prevents the
service wrapper (`restricks-server.exe`) from being run, and the execution
policy (e.g. `RemoteSigned`) refuses to run unsigned scripts having that mark,
i.e. the `.ps1` files (`restricks-server.ps1` and the `psytricks-lib.ps1` it
loads). The loop below therefore unblocks each file while moving it.

```PowerShell
Stop-Service RESTricksServer
Get-Service RESTricksServer  # has to show "Stopped"

foreach ($File in Get-ChildItem -File) {
    Unblock-File -Path $File.FullName
    Move-Item -Path $File.FullName -Destination $TargetDir -Force
}

Start-Service RESTricksServer
```

## 👀 Check the service

A failing server script may only stop a few seconds after the service has been
started, so check its status again after a short while:

```PowerShell
Start-Sleep -Seconds 10
Get-Service RESTricksServer  # has to show "Running"
```

The server script logs to the file given by the `-LogFile` parameter in the
`<startarguments>` of `restricks-server.xml` (if any, otherwise its output goes
to the logs of the service wrapper, see below), starting with a banner showing
the version, the controller address and the Citrix site, e.g.:

```text
PSyTricksVersion: 2.4.0
Citrix 'AdminAddress': cdc-01.vdi.example.xy
Citrix site: EXAMPLE (315c2684-8ce8-4fea-99a8-61b7ae6b4d33)
```

Errors occurring before the script's logging has been set up (e.g. a Citrix
snap-in failing to load, or the site not being determined) don't end up in
there, but in the logs of the service wrapper (WinSW) instead:

```PowerShell
# look up the server script's log file (if configured):
Select-String -Path "${TargetDir}\restricks-server.xml" -Pattern "-LogFile"

# the service wrapper's logs, for problems during the startup:
Get-Content -Tail 20 "${TargetDir}\restricks-server.wrapper.log"
Get-Content -Tail 20 "${TargetDir}\restricks-server.err.log"
Get-Content -Tail 20 "${TargetDir}\restricks-server.out.log"
```

To watch the server script's log, use `Get-Content -Tail 20 -Wait` with the
file found above (press Ctrl+C to stop).

Finally, a request to the `version` endpoint shows the `Status` the clients get
with every response (the server only listens on `localhost`):

```PowerShell
(Invoke-RestMethod "http://localhost:8080/version").Status
```
