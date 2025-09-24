@echo off
REM Production deployment script for Windows

echo 🚀 Starting production deployment...

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not installed. Please install Docker first.
    exit /b 1
)

REM Check if Docker Compose is installed
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose is not installed. Please install Docker Compose first.
    exit /b 1
)

REM Create .env file if it doesn't exist
if not exist .env (
    echo 📋 Creating .env file from template...
    copy .env.example .env
    echo ⚠️  Please edit .env file with your actual configuration values
    pause
)

REM Create logs directory
if not exist logs mkdir logs

REM Create SSL directory for certificates
if not exist ssl mkdir ssl

REM Build and start the production environment
echo 🔨 Building Docker containers...
docker-compose -f docker-compose.prod.yml build

echo 🚀 Starting production services...
docker-compose -f docker-compose.prod.yml up -d

REM Wait for services to be ready
echo ⏳ Waiting for services to start...
timeout /t 10

REM Check if services are running
docker-compose -f docker-compose.prod.yml ps | findstr "Up" >nul
if %errorlevel% equ 0 (
    echo ✅ Production deployment successful!
    echo 🌐 Application is running at:
    echo    - HTTP: http://localhost
    echo    - HTTPS: https://localhost ^(if SSL is configured^)
    echo    - Direct Streamlit: http://localhost:8501
    echo.
    echo 📊 Monitor logs with:
    echo    docker-compose -f docker-compose.prod.yml logs -f
    echo.
    echo 🛑 Stop services with:
    echo    docker-compose -f docker-compose.prod.yml down
) else (
    echo ❌ Deployment failed. Check logs:
    docker-compose -f docker-compose.prod.yml logs
    exit /b 1
)