from django.db.models import Count
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer

from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import VotingClassifier

# ✅ FIXED LINE (removed plot_confusion_matrix)
from sklearn.metrics import confusion_matrix, accuracy_score, classification_report

from Remote_User.models import ClientRegister_Model, brain_age_prediction, detection_ratio, detection_accuracy


def login(request):
    if request.method == "POST" and 'submit1' in request.POST:
        username = request.POST.get('username')
        password = request.POST.get('password')
        try:
            enter = ClientRegister_Model.objects.get(username=username, password=password)
            request.session["userid"] = enter.id
            return redirect('ViewYourProfile')
        except:
            pass
    return render(request, 'RUser/login.html')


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
            username=username, email=email, password=password,
            phoneno=phoneno, country=country, state=state,
            city=city, address=address, gender=gender
        )

        return render(request, 'RUser/Register1.html', {'object': "Registered Successfully"})

    return render(request, 'RUser/Register1.html')


def ViewYourProfile(request):
    userid = request.session['userid']
    obj = ClientRegister_Model.objects.get(id=userid)
    return render(request, 'RUser/ViewYourProfile.html', {'object': obj})


def Predict_BrainAge_Type(request):
    if request.method == "POST":

        idnumber = request.POST.get('idno')
        gender = request.POST.get('gender')
        age = request.POST.get('age')
        hypertension = request.POST.get('hypertension')
        heart_disease = request.POST.get('heart_disease')
        ever_married = request.POST.get('ever_married')
        work_type = request.POST.get('work_type')
        Residence_type = request.POST.get('Residence_type')
        avg_glucose_level = request.POST.get('avg_glucose_level')
        bmi = request.POST.get('bmi')
        smoking_status = request.POST.get('smoking_status')

        df = pd.read_csv('Healthcare_Datasets.csv')

        def apply_results(results):
            return 0 if results == 'No' else 1

        df['results'] = df['neurological_diseases'].apply(apply_results)

        X = df['idnumber']
        y = df['results']

        cv = CountVectorizer(lowercase=False, strip_accents='unicode', ngram_range=(1, 1))
        x = cv.fit_transform(df['idnumber'].apply(lambda x: np.str_(x)))

        from sklearn.model_selection import train_test_split
        X_train, X_test, y_train, y_test = train_test_split(x, y, test_size=0.20)

        models = []

        # Naive Bayes
        from sklearn.naive_bayes import MultinomialNB
        NB = MultinomialNB()
        NB.fit(X_train, y_train)
        models.append(('naive_bayes', NB))

        # SVM
        from sklearn import svm
        lin_clf = svm.LinearSVC()
        lin_clf.fit(X_train, y_train)
        models.append(('SVM', lin_clf))

        # Logistic Regression
        from sklearn.linear_model import LogisticRegression
        reg = LogisticRegression(random_state=0, solver='lbfgs').fit(X_train, y_train)
        models.append(('LogisticRegression', reg))

        # Decision Tree
        dtc = DecisionTreeClassifier()
        dtc.fit(X_train, y_train)
        models.append(('DecisionTreeClassifier', dtc))

        # KNN
        from sklearn.neighbors import KNeighborsClassifier
        kn = KNeighborsClassifier()
        kn.fit(X_train, y_train)
        models.append(('KNeighborsClassifier', kn))

        # Voting Classifier
        classifier = VotingClassifier(models)
        classifier.fit(X_train, y_train)

        aid = [idnumber]
        vector1 = cv.transform(aid).toarray()
        predict_text = classifier.predict(vector1)

        prediction = int(str(predict_text).replace("[", "").replace("]", ""))

        val = 'Long Age' if prediction == 0 else 'Short Age'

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