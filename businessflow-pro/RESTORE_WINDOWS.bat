@echo off
setlocal
cd /d "%~dp0"
set /p "dump=Path of dump without quotes: "
if not exist "%dump%" goto fail
for /f %%t in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMddHHmmss"') do set target=restore_%%t
choice /m "Restore into a separate database? No data will be replaced"
if errorlevel 2 exit /b 1
docker compose exec -T db pg_restore -l < "%dump%" >nul || goto fail
docker compose exec -T db createdb -U postgres -O flow %target% || goto fail
docker compose exec -T db pg_restore -e -1 -U postgres --role=flow --no-owner -d %target% < "%dump%" || goto fail
echo Inspect %target%. Active data unchanged.
pause
exit /b 0
:fail
echo Restore failed. Check dump and Docker.
pause
exit /b 1
