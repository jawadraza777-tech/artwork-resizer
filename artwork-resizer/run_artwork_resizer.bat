@echo off
setlocal

set "ARTWORK_FOLDER=%~1"

if "%ARTWORK_FOLDER%"=="" (
    set /p ARTWORK_FOLDER=Enter artwork folder path: 
)

if "%ARTWORK_FOLDER%"=="" (
    echo No folder path was entered.
    exit /b 1
)

python "%~dp0resize_artwork.py" "%ARTWORK_FOLDER%"

if errorlevel 1 (
    echo.
    echo Resizing failed.
    exit /b 1
)

echo.
echo Resizing completed successfully.
