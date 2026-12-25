@echo off
cd /d "%~dp0"
where python >nul 2>nul || (echo Python install korun: python.org ^(Add to PATH tick din^) & pause & exit /b 1)
if not exist venv python -m venv venv || goto :err
call venv\Scripts\activate.bat
pip install -r requirements.txt || goto :err
if not exist .env copy .env.example .env
python manage.py migrate || goto :err
python manage.py seed || goto :err
echo.
echo === Admin account banan ===
python manage.py createsuperuser
where git >nul 2>nul || (echo Git nai, push skip holo. git-scm.com theke install korun. & goto :run)
echo.
echo GitHub e "ostad-single-vendor-ecommerce" naam e EMPTY repository banan, tarpor key chapun.
start https://github.com/new
pause
if not exist .git git init
git config user.name >nul || git config user.name "raselurrahman0"
git config user.email >nul || git config user.email "raselurrahman0@users.noreply.github.com"
git add .
git commit -m "Single vendor ecommerce with SSLCommerz"
git branch -M main
git remote add origin https://github.com/raselurrahman0/ostad-single-vendor-ecommerce.git 2>nul
git push -u origin main || echo Push hoyni. Upore error ta dekhun.
:run
start http://127.0.0.1:8000
python manage.py runserver
pause
exit /b 0
:err
echo Error hoyeche. Upore lekha ta copy kore pathan.
pause
exit /b 1
