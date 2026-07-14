@echo off
echo ==================================================
echo         GitHub CRM Upload Automator
echo ==================================================
echo.

:: Ask for the GitHub repository link
set /p REPO_URL="Paste your GitHub repository URL (e.g. https://github.com/username/hcp-crm-module.git): "

if "%REPO_URL%"=="" (
    echo Error: You must enter a repository URL.
    pause
    exit /b
)

echo.
echo Initializing Git repository...
git init

echo.
echo Adding files to commit (excluding environment and temporary files)...
git add .

echo.
echo Committing files...
git commit -m "Upload CRM HCP Module"

echo.
echo Setting branch to main...
git branch -M main

echo.
echo Linking to your GitHub repository...
:: Remove origin if it already exists to avoid errors
git remote remove origin >nul 2>&1
git remote add origin %REPO_URL%

echo.
echo Pushing files to GitHub...
echo (If prompted, a browser window will open for you to log in and authorize GitHub).
git push -u origin main

echo.
echo ==================================================
echo                 UPLOAD COMPLETE!
echo ==================================================
echo.
pause
