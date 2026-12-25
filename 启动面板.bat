@echo off
rem 重要：本文件是 GBK 编码 + CRLF 换行。用记事本改它容易坏，改之前先备份。
chcp 936 >nul
cd /d "%~dp0"

set "PYEXE=py -3"
where py >nul 2>nul
if errorlevel 1 (
  where python >nul 2>nul
  if errorlevel 1 (
    echo.
    echo 找不到 Python，请先安装 Python 3 并勾选 Add to PATH。
    pause
    exit /b 1
  )
  set "PYEXE=python"
)

echo 正在启动控制面板，浏览器会自动打开...
echo 这个黑窗口别关，关掉就等于关面板，报告页的「立即重新搜索」也会失效。
echo.

rem Python 输出里有日文/emoji，控制台切 UTF-8 才不会乱码或报 UnicodeEncodeError
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
%PYEXE% app.py
set "RC=%errorlevel%"

chcp 936 >nul
if not "%RC%"=="0" (
  echo.
  echo ^>^>^> 面板异常退出，上面是错误信息，可以截图给 AI 看。
)
echo.
echo 面板已关闭。按任意键退出。
pause >nul
