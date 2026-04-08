from django.db.models import Count, Avg, Q
from django.shortcuts import render, redirect
import xlwt
from django.http import HttpResponse

import numpy as np
import pandas as pd

from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score

from Remote_User.models import ClientRegister_Model, brain_age_prediction, detection_ratio, detection_accuracy


# ✅ LOGIN BYPASS (IMPORTANT)
def serviceproviderlogin(request):
    return redirect('View_Remote_Users')


def View_BrainAge_Type_Ratio(request):
    detection_ratio.objects.all().delete()

    kword = 'Short Age'
    obj = brain_age_prediction.objects.filter(Q(Prediction=kword))
    total = brain_age_prediction.objects.count()

    if total != 0:
        ratio = (obj.count() / total) * 100
        if ratio != 0:
            detection_ratio.objects.create(names=kword, ratio=ratio)

    kword1 = 'Long Age'
    obj1 = brain_age_prediction.objects.filter(Q(Prediction=kword1))
    total1 = brain_age_prediction.objects.count()

    if total1 != 0:
        ratio1 = (obj1.count() / total1) * 100
        if ratio1 != 0:
            detection_ratio.objects.create(names=kword1, ratio=ratio1)

    obj = detection_ratio.objects.all()
    return render(request, 'SProvider/View_BrainAge_Type_Ratio.html', {'objs': obj})


def View_Remote_Users(request):
    obj = ClientRegister_Model.objects.all()
    return render(request, 'SProvider/View_Remote_Users.html', {'objects': obj})


def charts(request, chart_type):
    chart1 = detection_ratio.objects.values('names').annotate(dcount=Avg('ratio'))
    return render(request, "SProvider/charts.html", {'form': chart1, 'chart_type': chart_type})


def charts1(request, chart_type):
    chart1 = detection_accuracy.objects.values('names').annotate(dcount=Avg('ratio'))
    return render(request, "SProvider/charts1.html", {'form': chart1, 'chart_type': chart_type})


def View_Prediction_Of_Brain_Age_Type(request):
    obj = brain_age_prediction.objects.all()
    return render(request, 'SProvider/View_Prediction_Of_Brain_Age_Type.html', {'list_objects': obj})


def likeschart(request, like_chart):
    charts = detection_accuracy.objects.values('names').annotate(dcount=Avg('ratio'))
    return render(request, "SProvider/likeschart.html", {'form': charts, 'like_chart': like_chart})


def Download_Predicted_DataSets(request):
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename="Predicted_Data.xls"'

    wb = xlwt.Workbook(encoding='utf-8')
    ws = wb.add_sheet("sheet1")

    row_num = 0
    font_style = xlwt.XFStyle()
    font_style.font.bold = True

    data = brain_age_prediction.objects.all()

    for my_row in data:
        row_num += 1
        ws.write(row_num, 0, my_row.id, font_style)
        ws.write(row_num, 1, my_row.gender, font_style)
        ws.write(row_num, 2, my_row.age, font_style)
        ws.write(row_num, 3, my_row.hypertension, font_style)
        ws.write(row_num, 4, my_row.heart_disease, font_style)
        ws.write(row_num, 5, my_row.ever_married, font_style)
        ws.write(row_num, 6, my_row.work_type, font_style)
        ws.write(row_num, 7, my_row.Residence_type, font_style)
        ws.write(row_num, 8, my_row.avg_glucose_level, font_style)
        ws.write(row_num, 9, my_row.bmi, font_style)
        ws.write(row_num, 10, my_row.smoking_status, font_style)
        ws.write(row_num, 11, my_row.Prediction, font_style)

    wb.save(response)
    return response


# ✅ FINAL FIXED TRAIN MODEL
def train_model(request):
    detection_accuracy.objects.all().delete()

    df = pd.read_csv('Healthcare_Datasets.csv')

    # Convert target
    def apply_results(results):
        return 0 if results == 'No' else 1

    df['results'] = df['neurological_diseases'].apply(apply_results)

    # Convert categorical safely
    df['hypertension'] = df['hypertension'].astype(int)
    df['heart_disease'] = df['heart_disease'].astype(int)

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

    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)

    # SVM
    from sklearn import svm
    lin_clf = svm.LinearSVC()
    lin_clf.fit(X_train, y_train)
    predict_svm = lin_clf.predict(X_test)
    detection_accuracy.objects.create(names="SVM", ratio=accuracy_score(y_test, predict_svm) * 100)

    # Logistic Regression
    from sklearn.linear_model import LogisticRegression
    reg = LogisticRegression(max_iter=1000)
    reg.fit(X_train, y_train)
    y_pred = reg.predict(X_test)
    detection_accuracy.objects.create(names="Logistic Regression", ratio=accuracy_score(y_test, y_pred) * 100)

    # Decision Tree
    dtc = DecisionTreeClassifier()
    dtc.fit(X_train, y_train)
    dtcpredict = dtc.predict(X_test)
    detection_accuracy.objects.create(names="Decision Tree", ratio=accuracy_score(y_test, dtcpredict) * 100)

    # KNN
    from sklearn.neighbors import KNeighborsClassifier
    kn = KNeighborsClassifier()
    kn.fit(X_train, y_train)
    knpredict = kn.predict(X_test)
    detection_accuracy.objects.create(names="KNN", ratio=accuracy_score(y_test, knpredict) * 100)

    df.to_csv('Predicted_data.csv', index=False)

    obj = detection_accuracy.objects.all()
    return render(request, 'SProvider/train_model.html', {'objs': obj})