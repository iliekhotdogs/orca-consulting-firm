@echo off
setlocal
where py >nul 2>nul
if %ERRORLEVEL%==0 (
  py -3 "%~dp0atlas" %*
  exit /b %ERRORLEVEL%
)
python "%~dp0atlas" %*
exit /b %ERRORLEVEL%
