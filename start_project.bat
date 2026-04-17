@echo off
echo Starting Cold Chain Logistics Modules...

:: Start the Mock Cloud Backend in a new window
start "Mock Cloud Backend" cmd /k ".\venv\Scripts\activate.bat && python mock_cloud.py"

:: Give it 2 seconds to start
timeout /t 2 /nobreak >nul

:: Start the Fog Node in a new window
start "Fog Node Edge Gateway" cmd /k ".\venv\Scripts\activate.bat && python fog_node.py"

:: Give it 2 seconds to start
timeout /t 2 /nobreak >nul

:: Start the Sensors in a new window
start "IoT Truck Sensors" cmd /k ".\venv\Scripts\activate.bat && python sensors.py"

echo All services started! Opening Dashboard...

:: Open the website in their default browser
start dashboard\index.html
