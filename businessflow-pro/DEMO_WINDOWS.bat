@echo off
cd /d "%~dp0"
docker compose exec -T backend python entry.py python -m app.seed small && docker compose exec -T backend cat /demo/demo-access.txt
echo Keep this terminal private. These passwords are local demo credentials.
pause
