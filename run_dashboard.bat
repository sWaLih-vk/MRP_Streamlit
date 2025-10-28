@echo off
REM Navigate to project folder
cd /d C:\Users\Hp\Desktop\MRP_DEV

REM Activate virtual environment
call venv\Scripts\activate

REM Get local IP
for /f "tokens=2 delims=:" %%A in ('ipconfig ^| findstr "IPv4"') do set IP=%%A
set IP=%IP: =%

REM Show a popup with the URL
powershell -command "Add-Type -AssemblyName PresentationFramework;[System.Windows.MessageBox]::Show('Your dashboard URL: http://%IP%:8501','Streamlit Dashboard')"

REM Run Streamlit dashboard
streamlit run MRP_URBM\app.py --server.address=192.168.70.57 --server.port=8501

pause

