# launchpad - AI Agent Bake Off: Founder Edition 🧑‍🍳🚀

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Powered By: Google Cloud](https://img.shields.io/badge/Powered%20By-Google%20Cloud-4285F4?logo=google-cloud&logoColor=white)](https://cloud.google.com/)
[![Model: Gemini](https://img.shields.io/badge/Model-Gemini%202.5%20Pro-8E75B2)](https://deepmind.google/technologies/gemini/)

---

## 🚀 Getting Started

### Prerequisites
1.  **Google Cloud Project** with billing enabled.
2.  **Google Cloud CLI** installed and authenticated (`gcloud auth login`).
3.  **Node.js** (v20+) or **Python** (v3.10+).

### 1. Clone the Repository
```bash
git clone https://github.com/mzswchandy/launchpad.git
cd launchpad
```

### 2. Environment Setup
Create a `.env` file in the app folder. You will need your GCP Project ID and a Gemini API key.

```bash
# .env
GEMINI_API_KEY="your-api-key"
GOOGLE_GENAI_USE_VERTEXAI="0"

GOOGLE_CLOUD_PROJECT="your-project-id"
GOOGLE_APPLICATION_CREDENTIALS="./service-account-key.json" # If running locally
REGION="us-central1"
GOOGLE_GENAI_USE_VERTEXAI=FALSE
```

### 3. Backend Setup
Using the Vertex AI SDK.

```bash
cd app
python -m venv venv
source venv/bin/activate

# Install Vertex AI and API framework
pip install -r requirements.txt
# (Ensure google-cloud-aiplatform is in your requirements.txt)

# Run local server
uv run adk api_server 
```

### 4. Frontend Setup
```bash
cd ../frontend
npm install
npm run dev
```

---

## 🤖 AI Agent Configuration (Vertex AI)

*   **System Instructions:** Modify `app/agents.py` to edit any of the prompts.
*   **Function Calling:** Tools are defined in `app/media_tools.py/`.
*   **Models and configuration:** Can be found in `app/config.py`

---

## ☁️ Deployment (Google Cloud)

We use **Cloud Run** for a serverless, scalable container deployment.

### 1. Enable Required APIs
```bash
gcloud services enable run.googleapis.com \
    aiplatform.googleapis.com \
    cloudbuild.googleapis.com
```

### 2. Deploy Backend
```bash
cd app
# Build and Deploy to Cloud Run in one step
gcloud run deploy backend-agent \
    --source . \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars GOOGLE_CLOUD_PROJECT=your-project-id
```

### 3. Deploy Frontend
If using **Firebase Hosting** (Recommended for Frontends):
```bash
cd frontend
firebase init hosting
npm run build
firebase deploy
```

OR, if using **Cloud Run** for the frontend as well:
```bash
gcloud run deploy frontend-ui \
    --source . \
    --region us-central1 \
    --allow-unauthenticated
```

---

## 👥 The Team (Founders)

*   **[Zach Schandorf-Lartey]** - [GitHub](https://github.com/mzschandy) | [LinkedIn](www.linkedin.com/in/mzschandy)
*   **[Laxmi Harikumar]** - [GitHub](https://github.com/laxmi-genai) | [LinkedIn](https://www.linkedin.com/in/laxmi-harikumar/)

---

## 📄 License

This project is licensed under the MIT License.

### The MIT License (MIT)

Copyright (c) [Year] [Your Name/Organization]

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
