@echo off
echo ===================================================
echo     Starting FarmConnect AI+ Platform...
echo ===================================================
echo.
echo Starting the local server...
start /b python app.py
echo.
echo Waiting for server to start...
timeout /t 4 /nobreak > nul
echo.
echo Opening your website in the browser...
start http://127.0.0.1:5000
echo.
echo Website is now live locally! 
echo Keep this terminal window open while you use the website.
echo You can also refresh your Cloudflare link now.
echo.
pause
