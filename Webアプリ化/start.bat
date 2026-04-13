@echo off
chcp 65001 > nul
echo.
echo ========================================
echo  電子書籍+漫画 自動生成 Web アプリ
echo ========================================
echo.

cd /d "%~dp0backend"

:: パッケージ確認
echo [1/2] 依存パッケージを確認中...
pip install -r requirements.txt -q

echo.
echo [2/2] サーバーを起動中...
echo   → ブラウザで http://localhost:8000 を開いてください
echo   → 終了するには Ctrl+C を押してください
echo.

python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

pause
