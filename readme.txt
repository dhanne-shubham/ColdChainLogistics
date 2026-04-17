Cold Chain Logistics Tracker - Fog and Edge Computing CA

==================================================
1. SYSTEM REQUIREMENTS
==================================================
- Python 3.11+
- An AWS Account (For full backend deployment, though the backend is currently live for demo via the provided URLs)
- Node.js (Optional, if editing frontend pipeline)

==================================================
2. INSTALLATION & SETUP (LOCAL EDGE/SENSORS)
==================================================
1. Unzip the project folder to your local machine.
2. Open PowerShell or Command Prompt in the project folder.
3. Create a python virtual environment:
   python -m venv venv
4. Activate the virtual environment:
   .\venv\Scripts\activate.ps1
5. Install the required Python packages:
   pip install -r requirements.txt

==================================================
3. RUNNING THE SYSTEM
==================================================
We have provided an automated startup script for convenience on Windows:
1. Double-click the 'start_project.bat' file.
   (This will automatically start the Fog Node receiver and the 3 Truck IoT Sensors in separate terminal windows).

If you are on Mac/Linux or wish to run manually, open two separate terminals, activate the venv in both, and run:
Terminal 1: python fog_node.py
Terminal 2: python sensors.py

==================================================
4. VIEWING THE DASHBOARD
==================================================
The web dashboard is hosted on GitHub Pages:
https://dhanne-shubham.github.io/ColdChainLogistics/dashboard/index.html

Once the python scripts are running locally, check the website. Within 10 seconds, the Edge device will process the first batch, dispatch it to the AWS SQS Queue, and the web browser will pull the data dynamically from the AWS backend!

==================================================
5. AWS BACKEND DEPLOYMENT (CI/CD)
==================================================
The AWS Cloud backend is hosted via a GitHub Actions pipeline using AWS SAM. 
To deploy your own copy of the cloud architecture:
1. Push this repository to your GitHub account.
2. Add your AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY to GitHub Secrets.
3. Look at the .github/workflows/deploy.yml file. It automatically triggers a Serverless deployment of the Lambda, DynamoDB, API Gateway, and SQS Queue on push to the `main` branch.
