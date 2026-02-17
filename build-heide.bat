@echo off
setlocal enabledelayedexpansion

echo ==========================================
echo HEIDE Master Build Script for Windows
echo ==========================================
echo.

:: ==========================================
:: CHECK IF RUNNING IN WSL
:: ==========================================
set "IS_WSL=0"
if exist "%SystemRoot%\System32\wsl.exe" (
    echo WSL detected on this system.
    set /p CHOICE="Build using WSL instead of native Windows? (Y/N): "
    if /i "%CHOICE%"=="Y" (
        echo.
        echo Running build via WSL...
        wsl bash "%~dp0build-heide-wsl.sh"
        if errorlevel 1 (
            echo.
            echo WSL build failed!
            pause
            exit /b 1
        )
        echo.
        echo WSL Build complete! Files are in WSL filesystem.
        echo To access: wsl ls ~/heide-app/out-vscode/
        pause
        exit /b 0
    )
)

:: ==========================================
:: DETECT HARDWARE FOR OPTIMIZATION
:: ==========================================

:: Get number of CPU cores
for /f %%a in ('powershell -Command "(Get-CimInstance Win32_Processor).NumberOfLogicalProcessors"') do set CPU_CORES=%%a

:: Get total RAM in GB
for /f %%a in ('powershell -Command "[math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 0)"') do set RAM_GB=%%a

:: Detect GPU
for /f "skip=1 delims=" %%a in ('wmic path win32_VideoController get name') do (
    if not defined GPU_NAME set "GPU_NAME=%%a"
)
set GPU_NAME=%GPU_NAME: =%

:: Calculate optimal settings
set /a NODE_MEM_GB=%RAM_GB% * 3 / 4
if %NODE_MEM_GB% GTR 14 set NODE_MEM_GB=14
if %NODE_MEM_GB% LTR 4 set NODE_MEM_GB=4
set NODE_MEMORY=!NODE_MEM_GB!000

set /a PARALLEL_TASKS=%CPU_CORES% * 3 / 4
if %PARALLEL_TASKS% LTR 1 set PARALLEL_TASKS=1

echo Hardware Detected:
echo   CPU Cores: %CPU_CORES%
echo   RAM: %RAM_GB% GB
echo   GPU: %GPU_NAME%
echo.
echo Optimized Settings:
echo   Node.js Memory: %NODE_MEM_GB% GB
echo   Parallel Tasks: %PARALLEL_TASKS%
echo.

:: ==========================================
:: SET ENVIRONMENT VARIABLES
:: ==========================================

set NODE_OPTIONS=--max-old-space-size=%NODE_MEMORY%
set GULP_PARALLEM=%PARALLEL_TASKS%
set COMPRESSION_LEVEL=1
set ESBUILD_CACHE=1
set TSNODE_TRANSPILE_ONLY=1

echo.
echo Tip: For faster builds, add this to Windows Defender exclusions:
echo   %~dp0heide-app\out
echo.

:: ==========================================
:: MAIN BUILD STEPS
:: ==========================================

cd heide-app

:: Step 1: Install Dependencies
echo.
echo ==========================================
echo Step 1: Installing Dependencies
echo ==========================================
echo.

if not exist "node_modules" (
    echo Installing main dependencies...
    call npm install --no-audit --no-fund --prefer-offline
) else (
    echo Dependencies already installed.
)

if exist "node_modules\node-gyp" (
    echo.
    echo Rebuilding native modules...
    call npm rebuild
)

:: Step 2: Compile TypeScript
echo.
echo ==========================================
echo Step 2: Compiling TypeScript
echo ==========================================
echo.

call npm run compile
if errorlevel 1 (
    echo.
    echo ERROR: Compile failed!
    pause
    exit /b 1
)

:: Step 3: Build with Mangling
echo.
echo ==========================================
echo Step 3: Building with Mangling
echo ==========================================
echo.

call npm run compile-build
if errorlevel 1 (
    echo.
    echo ERROR: compile-build failed!
    pause
    exit /b 1
)

:: Step 4: Minify
echo.
echo ==========================================
echo Step 4: Minifying
echo ==========================================
echo.

call npm run minify-vscode
if errorlevel 1 (
    echo.
    echo ERROR: Minification failed!
    pause
    exit /b 1
)

:: Step 5: Package
echo.
echo ==========================================
echo Step 5: Packaging
echo ==========================================
echo.

:: Try to find a package task, otherwise skip
call npm run package 2>nul || echo "Package step skipped (no package task found)"

:: ==========================================
:: COMPLETE
:: ==========================================
echo.
echo ==========================================
echo BUILD COMPLETE!
echo ==========================================
echo.
echo Output location: heide-app\out-vscode\
echo.

dir out-vscode\*.exe /b 2>nul
dir out-vscode\VSCode\*.exe /b 2>nul

echo.
pause
