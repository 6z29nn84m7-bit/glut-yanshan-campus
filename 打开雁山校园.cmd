@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
set "APP=%LOCALAPPDATA%\Programs\Blender Foundation\Blender 5.3\blender.exe"
if not exist "%APP%" set "APP=%ProgramFiles%\Blender Foundation\Blender 5.3\blender.exe"
if not exist "%APP%" goto noapp
set "SCENE=%~dp0桂林理工大学_雁山校区.blend"
set "SIDEBAR=%~dp0tools\ys_panel.py"
if not exist "%SCENE%" goto nofile
if not exist "%SIDEBAR%" goto nofile
if /i "%~1"=="--check" goto check
start "" "%APP%" --disable-autoexec "%SCENE%" --python "%SIDEBAR%"
exit /b 0
:check
"%APP%" -b --factory-startup --disable-autoexec "%SCENE%" --python-exit-code 2 --python "%SIDEBAR%" --python-expr "import bpy; assert hasattr(bpy.types,'YS_PT_dashboard'); print('Yanshan ready',bpy.context.scene.name)"
exit /b %errorlevel%
:noapp
echo Blender 5.3 was not found. Open the .blend file directly in Blender 5.3.
pause
exit /b 2
:nofile
echo The campus model or tools\ys_panel.py is missing. Please keep the project folder together.
pause
exit /b 3
