@echo off
echo Menginstal pyinstaller jika belum ada...
pip install pyinstaller

echo Membangun executable...
pyinstaller --noconsole --onefile test.py

echo Selesai! File exe dapat ditemukan di folder "dist".
pause
