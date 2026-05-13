# Donny - An agent with browsing abilities

Donny is a an agent built with Python and Playwright. He has access to common file functions as well as a browser to browse the web.

## Quick Start
This section will guide you through setting up and runnning Donny.

### 1. Installation

**Clone the Repository**

```bash
git clone https://github.com/TylerShetrompf/donny-pub.git
```

**Create venv**
```bash
cd donny-pub
python3 -m venv .venv
source .venv/bin/activate
```

**Install Requirements**
```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Configuration

**Set Environment Variables**
1. Add your Gemini API Key to the .env-example file: GEMINI_API_KEY='your-gemini-api-key'

2. Adjust the master prompt in the .env-example file to your liking.

3. Rename .env-example to .env:
```bash
mv .env-example .env
```

### 3. Usage
```bash
python3 main.py --query "Open the browser and go to https://github.com/TylerShetrompf/donny-pub, then summarize the readme." --highlight --verbose 
```