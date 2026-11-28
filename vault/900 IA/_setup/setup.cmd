@echo off
rem Windows: duplo clique, ou "setup.cmd --check"
cd /d "%~dp0"
where py >nul 2>nul && (py -3 setup.py %* & goto fim)
where python >nul 2>nul && (python setup.py %* & goto fim)
echo Python 3 nao encontrado. Instale em https://www.python.org/downloads/ (marque "Add to PATH") e rode de novo.
:fim
pause
