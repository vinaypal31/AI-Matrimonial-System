💍 AI Matrimonial System

An AI-powered matrimonial web application built using FastAPI and Streamlit.  
This system allows users to create profiles, find matches using AI-based similarity, send interests, and manage authentication with OTP-based password reset.

🚀 Features

- 🔐 User Authentication (JWT based)
- 📧 OTP-based Password Reset (with expiry)
- 👤 Profile Creation & Update
- 🤖 AI-based Matchmaking (TF-IDF + Cosine Similarity)
- ❤️ Interest System (Send / Receive / Accept)
- 📊 Match Percentage Calculation
- 🌐 Interactive UI using Streamlit

🛠️ Tech Stack

- **Backend:** FastAPI  
- **Frontend:** Streamlit  
- **Database:** SQLite  
- **Authentication:** JWT  
- **AI Matching:** Scikit-learn (TF-IDF, Cosine Similarity)

⚙️ Installation & Setup

1. Clone Repository

git clone https://github.com/vinaypal31/AI-Matrimonial-System.git
cd AI-Matrimonial-System

2. Create Virtual Environment
python -m venv env
env\Scripts\activate

3. Install Dependencies
pip install -r requirements.txt

4. Run Backend (FastAPI)
uvicorn main:app --reload
👉 Backend runs on: http://127.0.0.1:8000

5. Run Frontend (Streamlit)
cd frontend
streamlit run app.py
👉 Frontend runs on: http://localhost:8501

🔄 Application Flow
Register / Login
Create Profile
View Matches (AI Based)
Send Interest
Accept / Reject Requests
Forgot Password → OTP → Reset Password


📸 Screenshots
🔐 Authentication
<p align="center">
  <img src="screenshots/Login.png" width="700"/>
  <br>
  <br>
  <img src="screenshots/Register.png" width="700"/>
</p>

👤 Profile
<p align="center">
  <img src="screenshots/Create_Profile.png" width="700"/>
  <br><br>
  <img src="screenshots/View_Profile.png" width="700"/>
</p>

🤖 AI Matching
<p align="center">
  <img src="screenshots/Match.png" width="700"/>
</p>

❤️ Interest System
<p align="center">
  <img src="screenshots/Interest.png" width="700"/>
  <br>
🔑 Password System
<p align="center">
  <img src="screenshots/Forget_Password.png" width="700"/>
  <br><br>
  <img src="screenshots/Reset_password.png" width="700"/>
  <br><br>
  <img src="screenshots/Update_Password.png" width="700"/>
</p>

📌 API Endpoints
POST /auth/register
POST /auth/login
PUT /auth/update
POST /auth/forgot
POST /auth/reset
POST /profile/create
GET /profile/view
PUT /profile/update
GET /profile/matches
POST /interest/send
GET /interest/received
POST /interest/accept

👨‍💻 Author
Vinay Pal
Python Developer | AI Enthusiast

⭐ Show your support
If you like this project, give it a ⭐ on GitHub!
