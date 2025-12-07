@echo off
chcp 65001 >nul
echo ========================================
echo   数据可视化交互系统 - 启动中...
echo ========================================
echo.

cd /d "%~dp0"

echo 正在启动应用，请稍候...
echo 浏览器将自动打开，如果没有自动打开，请访问: http://localhost:8501
echo.
echo 按 Ctrl+C 可以停止应用
echo.

D:/Anaconda/envs/MyPytorch_env/python.exe -m streamlit run "交互页面代码.py"

pause

