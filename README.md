# 🧠 Brain Age Prediction System

## 📌 Project Overview
This project predicts brain age based on user health data using Machine Learning models integrated with a Django web application.

---

## 🚀 Features
- User Registration & Login System
- Brain Age Prediction (Long Age / Short Age)
- Machine Learning Models:
  - Naive Bayes
  - SVM
  - Logistic Regression
  - Decision Tree
  - KNN
  - Voting Classifier
- Stores prediction results in database

---

## 🛠️ Technologies Used
- Python
- Django
- Machine Learning (scikit-learn)
- Pandas, NumPy
- SQLite Database

---

## 📂 Project Structure

Predicting_Brain_Age/
│── predicting_brain_age/
│ ├── manage.py
│ ├── predicting_brain_age/
│ ├── Remote_User/
│ ├── Service_Provider/
│ ├── Template/
│ ├── db.sqlite3
│ └── requirements.txt


---

## ⚙️ Installation & Setup

### 1️⃣ Clone the repository

git clone <your-repo-link>
cd Predicting_Brain_Age


### 2️⃣ Create virtual environment

python3.10 -m venv venv
source venv/bin/activate


### 3️⃣ Install dependencies

pip install -r requirements.txt


### 4️⃣ Run migrations

python manage.py makemigrations
python manage.py migrate


### 5️⃣ Run server

python manage.py runserver


---

## 🌐 Usage
- Open browser: http://127.0.0.1:8000/
- Register new user
- Enter health details
- Get brain age prediction

---

## 📊 Output
- Prediction: Long Age / Short Age
- Stored in database

---

## 🎯 Future Improvements
- Improve model accuracy
- Add deep learning models
- Deploy on cloud (AWS/Render)
- Better UI/UX

---

## 👨‍💻 Author
Vamshi Goud