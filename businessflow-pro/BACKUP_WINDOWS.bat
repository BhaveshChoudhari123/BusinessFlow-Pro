@echo off
setlocal
cd /d "%~dp0"
if not exist backups mkdir backups
for /f %%t in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd-HHmmss-fff"') do set name=backups\flow-%%t.dump
docker compose exec -T db pg_dump -U postgres -d businessflow -Fc > "%name%.tmp" || goto fail
docker compose exec -T db pg_restore -l < "%name%.tmp" >nul || goto fail
move "%name%.tmp" "%name%"
echo Backup saved to %name%
pause
exit /b 0
:fail
echo Backup failed. Do not use the temporary file.
pause
exit /b 1
