@echo off
rem IT 系统自动巡检：Windows 任务计划直接调用本脚本
rem 需要先安装 Python 3.8+ 和 requirements.txt
cd /d %~dp0
python src\main.py -c config\config.yaml %*
exit /b %ERRORLEVEL%
