@echo off
rem Makes dist\Rained visualiser\Rained visualiser.exe. Needs: pip install -r requirements.txt pyinstaller
cd /d "%~dp0"
python -m PyInstaller --noconfirm --windowed --name "Rained visualiser" --add-data "plugin;plugin" ^
  --hidden-import numba.np.ufunc.workqueue --hidden-import numba.np.ufunc.omppool ^
  --hidden-import kernels --hidden-import level --hidden-import renderer ^
  --exclude-module tkinter --exclude-module setuptools --exclude-module numba.tests --exclude-module scipy ^
  rained_visualiser.py
