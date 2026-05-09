@echo off
%1 mshta vbscript:CreateObject("Shell.Application").ShellExecute("cmd.exe","/c %~s0 ::","","runas",1)(window.close)&&exit
cd /d "%~dp0"

call:CheckEnv
set VENV_DIR=venv
if not exist %VENV_DIR% (
python -m venv venv
)
call .\venv\Scripts\activate

curl -LsSf https://astral.sh/uv/install.bat | uv pip install PyQt5 pywin32 redbaron

set Program=%cd%\SysFarm.bat
set LnkName=SysFarm.exe
set WorkDir=%cd%
set ICON=%cd%\assets\appicon.ico
set Desc=SysFarm

if not defined WorkDir call:GetWorkDir "%Program%"
(echo Set WshShell=CreateObject("WScript.Shell"^)
echo strDesKtop=WshShell.SpecialFolders("DesKtop"^)
echo Set oShellLink=WshShell.CreateShortcut(strDesKtop^&"\%LnkName%.lnk"^)
echo oShellLink.TargetPath="%Program%"
echo oShellLink.WorkingDirectory="%WorkDir%"
echo oShellLink.IconLocation ="%ICON%"
echo oShellLink.Description="%Desc%"
echo oShellLink.WindowStyle=1
echo oShellLink.Save)>makelnk.vbs
makelnk.vbs
del /f /q makelnk.vbs
exit

goto :eof
:GetWorkDir
set WorkDir=%~dp1
set WorkDir=%WorkDir:~,-1%
goto :eof

goto :eof
:CheckEnv
for /f "tokens=1" %%i in ('pip --version ^| findstr /C:"pip"')  do ^
set PIPVER=%%i
if not "%PIPVER%" == "pip" (
	.\tools\python-3.12.3-amd64.exe /quiet InstallAllUsers=1 PrependPath=1
)
goto :eof