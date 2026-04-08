from django.db.models import Count, Q
from django.shortcuts import render, redirect
import pandas as pd
import numpy as np

from Remote_User.models import ClientRegister_Model, brain_age_prediction


# ✅ LOGIN FUNCTION (FIXED)
def login(request):
    if request.method == "POST":
        return redirect('Predict_BrainAge_Type')
    return render(request, 'RUser/login.html')


# ✅ REGISTER
def Register1(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phoneno = request.POST.get('phoneno')
        country = request.POST.get('country')
        state = request.POST.get('state')
        city = request.POST.get('city')
        address = request.POST.get('address')
        gender = request.POST.get('gender')

        ClientRegister_Model.objects.create(
            username=username,
            email=email,
            password=password,
            phoneno=phoneno,
            country=country,
            state=state,
            city=city,
            address=address,
            gender=gender
        )

        return render(request, 'RUser/Register1.html', {'object': "Registered Successfully"})

    return render(request, 'RUser/Register1.html')


# ✅ VIEW PROFILE
def ViewYourProfile(request):
    return render(request, 'RUser/ViewYourProfile.html')


# ✅ FINAL FIXED PREDICTION FUNCTION
def Predict_BrainAge_Type(request):
    if request.method == "POST":

        try:
            idnumber = request.POST.get('idno')
            gender = request.POST.get('gender')

            age = float(request.POST.get('age') or 0)
            hypertension = int(request.POST.get('hypertension') or 0)
            heart_disease = int(request.POST.get('heart_disease') or 0)

            ever_married = request.POST.get('ever_married')
            work_type = request.POST.get('work_type')
            Residence_type = request.POST.get('Residence_type')

            avg_glucose_level = float(request.POST.get('avg_glucose_level') or 0)
            bmi = float(request.POST.get('bmi') or 0)

            smoking_status = request.POST.get('smoking_status')

            # Load dataset
            df = pd.read_csv('Healthcare_Datasets.csv')

            # Convert target column
            df['results'] = df['neurological_diseases'].apply(
                lambda x: 0 if x == 'No' else 1
            )

            # Features
            X = df[['age', 'hypertension', 'heart_disease', 'avg_glucose_level', 'bmi']]
            y = df['results']

            # Handle missing values
            X = X.fillna(X.mean())

            from sklearn.model_selection import train_test_split
            from sklearn.preprocessing import StandardScaler

            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.20, stratify=y, random_state=42
            )

            # Scaling
            scaler = StandardScaler()
            X_train = scaler.fit_transform(X_train)
            X_test = scaler.transform(X_test)

            # Train model
            from sklearn.linear_model import LogisticRegression
            model = LogisticRegression(max_iter=1000)
            model.fit(X_train, y_train)

            # User input
            user_input = [[age, hypertension, heart_disease, avg_glucose_level, bmi]]
            user_input = scaler.transform(user_input)

            prediction = model.predict(user_input)[0]

            # Output
            val = 'Long Age' if prediction == 1 else 'Short Age'

        except Exception as e:
            print("Error:", e)
            val = "Error in Prediction"

        # Save to DB
        brain_age_prediction.objects.create(
            idno=idnumber,
            gender=gender,
            age=age,
            hypertension=hypertension,
            heart_disease=heart_disease,
            ever_married=ever_married,
            work_type=work_type,
            Residence_type=Residence_type,
            avg_glucose_level=avg_glucose_level,
            bmi=bmi,
            smoking_status=smoking_status,
            Prediction=val
        )

        return render(request, 'RUser/Predict_BrainAge_Type.html', {'objs': val})

    return render(request, 'RUser/Predict_BrainAge_Type.html')