@echo off
powershell -command "& { $WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\auto.lnk'); $Shortcut.TargetPath = '%~dp0auto.bat'; $Shortcut.Save() }"
echo Shortcut added to startup.
