@echo off
setlocal
cd /d "%~dp0"
where docker >nul 2>&1 || goto missing
docker compose version || goto missing
docker info >nul 2>&1 || goto missing
if not exist .env copy /y .env.example .env >nul
for /f "tokens=2 delims==" %%P in ('findstr /b WEB_PORT= .env') do set WEB_PORT=%%P
if not defined WEB_PORT set WEB_PORT=8080
for /f "tokens=2 delims==" %%P in ('findstr /b MAIL_PORT= .env') do set MAIL_PORT=%%P
if not defined MAIL_PORT set MAIL_PORT=8025
docker compose ps -q --status running nginx | findstr . >nul && goto launch
powershell -NoProfile -Command "foreach($p in @(%WEB_PORT%,%MAIL_PORT%)){if(Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue){Write-Host ('Port busy: '+$p); exit 1}}" || goto fail
:launch
echo Building BusinessFlow Pro. The first launch downloads dependencies.
docker compose up --build -d || goto fail
for /l %%i in (1,1,90) do (
  curl.exe -fsS http://localhost:%WEB_PORT%/health/ready >nul 2>&1 && goto ready
  timeout /t 2 /nobreak >nul
)
goto fail
:ready
echo Ready. Create a new company or use DEMO_WINDOWS.bat for synthetic records.
start "" "http://localhost:%WEB_PORT%"
exit /b 0
:missing
echo Install and start Docker Desktop with Linux containers and Compose v2.
pause
exit /b 1
:fail
docker compose ps
docker compose logs --tail=25 backend nginx db
echo Check Docker and ports in .env. See docs\TROUBLESHOOTING.md.
pause
exit /b 1
