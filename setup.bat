@echo off
setlocal enabledelayedexpansion

echo ======================================
echo Setup Script for Queue Project
echo ======================================
echo.

REM Check if Node.js is installed
echo Checking for Node.js...
where node >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo Node.js not found. Installing Node.js via winget...
    winget install OpenJS.NodeJS
    if %ERRORLEVEL% neq 0 (
        echo Failed to install Node.js. Please install it manually.
        pause
        exit /b 1
    )
    echo Node.js installed successfully.
    echo Please restart your terminal and run this script again to refresh PATH.
    pause
    exit /b 0
) else (
    echo Node.js is already installed.
    node --version
)

echo.

REM Check if oha is installed
echo Checking for oha...
where oha >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo oha not found. Installing oha via winget...
    winget install hatoo.oha
    if %ERRORLEVEL% neq 0 (
        echo Failed to install oha. Please install it manually.
        pause
        exit /b 1
    )
    echo oha installed successfully.
    echo Please restart your terminal and run this script again to refresh PATH.
    pause
    exit /b 0
) else (
    echo oha is already installed.
    oha --version
)

echo.
echo ======================================
echo All dependencies are installed!
echo ======================================
echo.
echo Installing Node.js packages...
call npm install
if %ERRORLEVEL% neq 0 (
    echo Failed to install Node.js packages.
    pause
    exit /b 1
)

echo.
echo Setup complete!
echo.
echo Next steps:
echo 1. Install Python dependencies: npm run fastapi:install
echo 2. Start Express server: npm run express:start
echo 3. Start FastAPI server: npm run fastapi:dev
echo 4. Run load tests: npm run express:load or npm run fastapi:load
echo.
pause
