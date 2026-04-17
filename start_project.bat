@echo off
echo Starting Cold Chain Logistics Modules (AWS MODE)...

:: Start the Fog Node in a new window
start "Fog Node Edge Gateway" cmd /k ".\venv\Scripts\activate.bat && python fog_node.py"

:: Give it 2 seconds to start
timeout /t 2 /nobreak >nul

:: Start the Sensors in a new window
start "IoT Truck Sensors" cmd /k ".\venv\Scripts\activate.bat && python sensors.py"

echo All services started! Operating in AWS Mode...

:: Open the website in their default browser
start dashboard\index.html
