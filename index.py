from django.http import HttpResponse
from django.shortcuts import render
import pymysql
import requests
from datetime import date
import pandas as pd   
from django.shortcuts import render
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from bs4 import BeautifulSoup
import requests
import pymysql
import requests
import os
import pandas as pd
from sklearn.linear_model import LinearRegression
current_dir = os.path.dirname(os.path.abspath(__file__)) # ADD THIS LINE
mydb=pymysql.connect(host="localhost",user="root",password="root",database="crop",charset='latin1')

def page1(request):
    return render(request,"index.html")
def userhome(request):
    return render(request,"userdashboard.html")
def aboutus(request):
    return render(request,"aboutus.html")
def login(request):
    return render(request,"login.html")

def logout(request):
    return render(request,"login.html")


def uploadimg(request):
    return render(request,"uploadimg.html")

def register(request):
    return render(request,"register.html")
def ourteam(request):
    return render(request,"ourteam.html")
def contact(request):
    return render(request,"contact.html")
def adminhome(request):
    return render(request,"admindashboard.html")

def symbased(request):
    return render(request,"symbased.html")

def doregister(request):
    name=request.POST.get('name')
    contact=request.POST.get('contact')
    email=request.POST.get('email')
    password=request.POST.get('password')
    sql="INSERT INTO user(name,contact,email,password) VALUES (%s,%s,%s,%s)";
    values=(name,contact,email,password)
    cur=mydb.cursor()
    cur.execute(sql,values)
    mydb.commit()
    return render(request,"login.html")

def viewuser(request):
    content={}
    payload=[]
    q1="select * from user";
    cur=mydb.cursor()
    cur.execute(q1)
    res=cur.fetchall()
    for x in res:
        content={'name':x[0],"contact":x[1],"email":x[2],"uid":x[4]}
        payload.append(content)
        content={}
    return render(request,"viewuser.html",{'list': {'items':payload}})


def doremove(request):

    uid= request.GET.get("uid")
    q1=" delete from user where uid=%s";
    values=(uid,)
    cur=mydb.cursor()
    cur.execute(q1,values)
    mydb.commit()
    return viewuser(request)

def prevpred(request):
    content={}
    payload=[]
    uid=request.session['uid']
    q1="select * from smp where uid=%s";
    values=(uid)
    cur=mydb.cursor()
    cur.execute(q1,values)
    res=cur.fetchall()
    for x in res:
        content={'N':x[0],"P":x[1],"K":x[2],"T":x[3],'H':x[4],"ph":x[5],"rainfall":x[6],"pred":x[8]}
        payload.append(content)
        content={}
    return render(request,"prevpred.html",{'list': {'items':payload}})

def viewpredicadmin(request):
    content={}
    payload=[]
    q1="select * from user";
    cur=mydb.cursor()
    cur.execute(q1)
    res=cur.fetchall()
    for x in res:
        content={'name':x[0],"contact":x[1],"email":x[2],"uid":x[4]}
        payload.append(content)
        content={}
    return render(request,"prevpredadmin.html",{'list': {'items':payload}})
    



def dologin(request):
    sql="select * from user";
    cur=mydb.cursor()
    cur.execute(sql)
    data=cur.fetchall()
    email=request.POST.get('username')
    password=request.POST.get('password')
    name="";    
    uid="";
    isfound="0";
    content={}
    payload=[]
    print(email)
    print(password)
    if(email=="admin" and password=="admin"):
        print("print")
        return render(request,"userdashboard.html")
    else:
        for x in data:
           if(x[2]==email and x[3]==password):
               request.session['uid']=x[4]
               request.session['name']=x[0]
               request.session['contact']=x[1]
               request.session['email']=x[2]
               request.session['pass']=x[3]
               isfound="1"
        if(isfound=="1"):
            return render(request,"userdashboard.html")
        else:
            return render(request,"error.html")

import cv2
import numpy as np
from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
from tensorflow.keras.models import load_model
import os

# Load the trained model
model = load_model(os.path.join(current_dir, 'Model', 'skin_disease_model.h5'), compile=False)

# Define the class names
class_names = ["Acne", "Melasma", "Eczema", "Psoriasis", "Rashes"]

def predict_disease(request):
    if request.method == 'POST' and request.FILES.get('image'):
        # Handle the uploaded image
        image_file = request.FILES['image']
        fs = FileSystemStorage()
        filename = fs.save(image_file.name, image_file)
        uploaded_file_url = fs.url(filename)

        # Load and preprocess the input image
        image_path = os.path.join(fs.location, filename)
        image = cv2.imread(image_path)
        resized_image = cv2.resize(image, (100, 100))  # Resize the image to match the input size of the model
        input_image = np.expand_dims(resized_image, axis=0)  # Add batch dimension

        # Normalize pixel values to range [0, 1]
        input_image = input_image.astype('float32') / 255.0

        # Make predictions
        predictions = model.predict(input_image)

        # Interpret the prediction results
        predicted_class_index = np.argmax(predictions)
        predicted_class = class_names[predicted_class_index]
        confidence = predictions[0][predicted_class_index]

        # Store the prediction in the session
        request.session['predicted_class'] = predicted_class
        request.session['confidence'] = float(confidence)

        # Debugging: Print session data
        print("Session Data Set: ", request.session['predicted_class'], request.session['confidence'])

        # Return the result to the template
        return render(request, 'imgpredict.html', {
            'predicted_class': predicted_class,
            'confidence': confidence,
            'uploaded_file_url': uploaded_file_url,
        })

    return render(request, 'imgpredict.html')

# def temp1(request):
#     # Retrieve the stored predictions and plots from the session
    
#     accuracy_plot_data_uri = request.session.get('accuracy_plot_data_uri', 'No data')  # Retrieve accuracy plot
#     f1_plot_data_uri = request.session.get('f1_plot_data_uri', 'No data')  # Retrieve F1 score plot

#     # Debugging: Print retrieved session data
#     print("Retrieved Session Data: ", stored_predicted_class, stored_confidence, final_prediction)

#     # Pass the stored predictions and plots to the template
#     return render(request, 'compare.html', {
#         'predicted_class': stored_predicted_class,
#         'confidence': stored_confidence,
#         'final_prediction': final_prediction,  # Include final_prediction in the context
#         'accuracy_plot_data_uri': accuracy_plot_data_uri,  # Pass accuracy plot data URI
#         'f1_plot_data_uri': f1_plot_data_uri,  # Pass F1 score plot data URI
#     })


from django.shortcuts import render, redirect
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
import pandas as pd
from sklearn.metrics import precision_score, recall_score, f1_score, accuracy_score, confusion_matrix
def random_forest_metrics(request):
    # Load the dataset
    df = pd.read_csv(os.path.join(current_dir, 'dataset', 'SKIN.csv'))
    # Split data into features and target variable
    X = df.drop(columns=['prognosis'])  # Features
    y = df['prognosis']  # Target variable

    # Split the dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Train the Random Forest model
    model = RandomForestClassifier()
    model.fit(X_train, y_train)
    # Get user input from the form
    symptoms = []
    form_data = {}
    for key in request.POST:
        if key != 'csrfmiddlewaretoken':  # Exclude CSRF token
            symptoms.append(1 if request.POST[key] == 'yes' else 0)
            form_data[key] = request.POST[key]
    request.session["my_list"]=symptoms
    print(symptoms)
    # Perform prediction using the trained model
    prediction = model.predict([symptoms])
    
    #---------------Perform evaluation--------------
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred,average='macro')
    print("F1",f1)
    prec = precision_score(y_test, y_pred,average='macro')
    recall = recall_score(y_test, y_pred,average='macro')
    print("Prec",prec)
    print("Recall",recall)
    # Store prediction and metrics in the session
    #request.session['random_forest_prediction'] = prediction[0] if prediction else None
    #request.session['random_forest_accuracy'] = round(accuracy * 100, 2)
    #request.session['random_forest_f1'] = round(f1 * 100, 2)
    #request.session['random_forest_prec'] = prec
    #request.session['random_forest_rec'] = recall
    # Pass the prediction result, evaluation metrics, and form data to the template
    context = {
        'accuracy': accuracy,
        'f1_score': f1,
        'prediction': prediction,
        'prec': prec,
        'recall':recall
        #'form_data': form_data
    }
    return render(request, 'result1.html', context)

def naive_bayes_metrics(request):
    # Load the dataset
    print(request.session["my_list"])
    df = pd.read_csv(os.path.join(current_dir, 'dataset', 'SKIN.csv'))

    # Split data into features and target variable
    X = df.drop(columns=['prognosis'])  # Features
    y = df['prognosis']  # Target variable

    # Split the  dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Train the Naive Bayes model
    model = GaussianNB()
    model.fit(X_train, y_train)

    if request.method == 'POST':
        # Get user input from the form
        symptoms = []
        form_data = {}
        for key in request.POST:
            if key != 'csrfmiddlewaretoken':  # Exclude CSRF token
                symptoms.append(1 if request.POST[key] == 'yes' else 0)
                form_data[key] = request.POST[key]

        # Perform prediction using the trained model
        prediction = model.predict([request.session["my_list"]])

        # Perform evaluation
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred, average='weighted')

        # Store prediction and metrics in the session
        request.session['naive_bayes_prediction'] = prediction[0] if prediction else None
        request.session['naive_bayes_accuracy'] = round(accuracy * 100, 2)
        request.session['naive_bayes_f1'] = round(f1 * 100, 2)

    # Pass the prediction result, evaluation metrics, and form data to the template
    context = {
        'accuracy': request.session.get('naive_bayes_accuracy'),
        'f1_score': request.session.get('naive_bayes_f1'),
        'prediction': request.session.get('naive_bayes_prediction'),
        'form_data': form_data
    }
    return render(request, 'result2.html', context)

def decision_tree_metrics(request):
    # Load the dataset
    df = pd.read_csv(os.path.join(current_dir, 'dataset', 'SKIN.csv'))

    # Split data into features and target variable
    X = df.drop(columns=['prognosis'])  # Features
    y = df['prognosis']  # Target variable

    # Split the dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Train the Decision Tree model
    model = DecisionTreeClassifier()
    model.fit(X_train, y_train)

    if request.method == 'POST':
        # Get user input from the form
        symptoms = []
        form_data = {}
        for key in request.POST:
            if key != 'csrfmiddlewaretoken':  # Exclude CSRF token
                symptoms.append(1 if request.POST[key] == 'yes' else 0)
                form_data[key] = request.POST[key]

        # Perform prediction using the trained model
        prediction = model.predict([request.session["my_list"]])

        # Perform evaluation
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred, average='weighted')

        # Store prediction and metrics in the session
        request.session['decision_tree_prediction'] = prediction[0] if prediction else None
        request.session['decision_tree_accuracy'] = round(accuracy * 100, 2)
        request.session['decision_tree_f1'] = round(f1 * 100, 2)

    # Pass the prediction result, evaluation metrics, and form data to the template
    context = {
        'accuracy': request.session.get('decision_tree_accuracy'),
        'f1_score': request.session.get('decision_tree_f1'),
        'prediction': request.session.get('decision_tree_prediction'),
        'form_data': form_data
    }
    return render(request, 'result3.html', context)

def knn_metrics(request):
    # Load the dataset
    df = pd.read_csv(os.path.join(current_dir, 'dataset', 'SKIN.csv'))

    # Split data into features and target variable
    X = df.drop(columns=['prognosis'])  # Features
    y = df['prognosis']  # Target variable

    # Split the dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Train the KNN model
    model = KNeighborsClassifier()
    model.fit(X_train, y_train)

    if request.method == 'POST':
        # Get user input from the form
        symptoms = []
        form_data = {}
        for key in request.POST:
            if key != 'csrfmiddlewaretoken':  # Exclude CSRF token
                symptoms.append(1 if request.POST[key] == 'yes' else 0)
                form_data[key] = request.POST[key]

        # Perform prediction using the trained model
        prediction = model.predict([request.session["my_list"]])

        # Perform evaluation
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred, average='weighted')

        # Store prediction and metrics in the session
        request.session['knn_prediction'] = prediction[0] if prediction else None
        request.session['knn_accuracy'] = round(accuracy * 100, 2)
        request.session['knn_f1'] = round(f1 * 100, 2)

    # Pass the prediction result, evaluation metrics, and form data to the template
    context = {
        'accuracy': request.session.get('knn_accuracy'),
        'f1_score': request.session.get('knn_f1'),
        'prediction': request.session.get('knn_prediction'),
        'form_data': form_data
    }
    return render(request, 'result4.html', context)



import matplotlib.pyplot as plt
import numpy as np
from io import BytesIO
import base64
from django.shortcuts import render

def temp(request):
    # Access the stored predictions and metrics from the session
    rf_prediction = request.session.get('random_forest_prediction')
    rf_accuracy = request.session.get('random_forest_accuracy')
    rf_f1 = request.session.get('random_forest_f1')
    
    nb_prediction = request.session.get('naive_bayes_prediction')
    nb_accuracy = request.session.get('naive_bayes_accuracy')
    nb_f1 = request.session.get('naive_bayes_f1')
    
    dt_prediction = request.session.get('decision_tree_prediction')
    dt_accuracy = request.session.get('decision_tree_accuracy')
    dt_f1 = request.session.get('decision_tree_f1')
    
    knn_prediction = request.session.get('knn_prediction')
    knn_accuracy = request.session.get('knn_accuracy')
    knn_f1 = request.session.get('knn_f1')

    # Calculate the proposed metrics: average accuracy and F1 score across all algorithms
    proposed_metric1 = (rf_accuracy + nb_accuracy + dt_accuracy + knn_accuracy) / 4
    proposed_metric = (rf_f1 + nb_f1 + dt_f1 + knn_f1) / 4

    # Determine the final prediction based on the given conditions
    if rf_prediction == nb_prediction == dt_prediction == knn_prediction:
        final_prediction = rf_prediction
    elif rf_prediction == nb_prediction:
        final_prediction = rf_prediction
    elif rf_prediction == dt_prediction:
        final_prediction = rf_prediction
    elif rf_prediction == knn_prediction:
        final_prediction = rf_prediction
    elif nb_prediction == dt_prediction:
        final_prediction = nb_prediction
    elif nb_prediction == knn_prediction:
        final_prediction = nb_prediction
    elif dt_prediction == knn_prediction:
        final_prediction = dt_prediction
    else:
        final_prediction = "No consistent prediction"

    
    request.session['final_prediction'] = final_prediction    

    # Generate bar graphs for accuracy and F1 score
    labels = ['Random Forest', 'Naive Bayes', 'Decision Tree', 'KNN', 'Proposed']
    accuracy_scores = [rf_accuracy, nb_accuracy, dt_accuracy, knn_accuracy, proposed_metric1]
    f1_scores = [rf_f1, nb_f1, dt_f1, knn_f1, proposed_metric]

    x = np.arange(len(labels))

    # Plot for Accuracy
    fig, ax = plt.subplots()
    ax.bar(x, accuracy_scores, color=['blue', 'orange', 'green', 'red', 'purple'])
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_xlabel('Algorithms')
    ax.set_ylabel('Accuracy')
    ax.set_title('Accuracy Comparison')

    # Save the Accuracy plot to a bytes object
    buffer_accuracy = BytesIO()
    plt.savefig(buffer_accuracy, format='png')
    buffer_accuracy.seek(0)
    accuracy_plot_data_uri = base64.b64encode(buffer_accuracy.getvalue()).decode('utf-8')
    plt.close()

    # Plot for F1 Score
    fig, ax = plt.subplots()
    ax.bar(x, f1_scores, color=['blue', 'orange', 'green', 'red', 'purple'])
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_xlabel('Algorithms')
    ax.set_ylabel('F1 Score')
    ax.set_title('F1 Score Comparison')

    # Save the F1 Score plot to a bytes object
    buffer_f1 = BytesIO()
    plt.savefig(buffer_f1, format='png')
    buffer_f1.seek(0)
    f1_plot_data_uri = base64.b64encode(buffer_f1.getvalue()).decode('utf-8')
    plt.close()

    # Pass the plot data URIs to the template
    context = {
        'rf_prediction': rf_prediction,
        'nb_prediction': nb_prediction,
        'dt_prediction': dt_prediction,
        'knn_prediction': knn_prediction,
        'rf_accuracy': rf_accuracy,
        'nb_accuracy': nb_accuracy,
        'dt_accuracy': dt_accuracy,
        'knn_accuracy': knn_accuracy,
        'rf_f1': rf_f1,
        'nb_f1': nb_f1,
        'dt_f1': dt_f1,
        'knn_f1': knn_f1,
        'final_prediction': final_prediction,
        'accuracy_plot_data_uri': accuracy_plot_data_uri,
        'f1_plot_data_uri': f1_plot_data_uri,
    }

    return render(request, 'final.html', context)





from django.shortcuts import render
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
import pandas as pd
import io

def compare(request):
    # Load the dataset
    df = df = pd.read_csv(os.path.join(current_dir, 'dataset', 'SKIN.csv'))

    # Split data into features and target variable
    X = df.drop(columns=['prognosis'])  # Features
    y = df['prognosis']  # Target variable

    # Split the dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Define the algorithms
    algorithms = {
        "Random Forest": RandomForestClassifier(),
        "Naive Bayes": GaussianNB(),
        "Decision Tree": DecisionTreeClassifier(),
        "K-Nearest Neighbors": KNeighborsClassifier()
    }

    results = []

    for name, model in algorithms.items():
        # Train the model
        model.fit(X_train, y_train)
        
        # Perform evaluation
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred, average='weighted')
        
        results.append({
            'algorithm': name,
            'accuracy': round(accuracy * 100, 2),
            'f1_score': round(f1 * 100, 2)
        })

    # Pass the results to the template
    context = {
        'results': results
    }
    return render(request, 'finalresult.html', context)




from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.metrics import accuracy_score, f1_score
import numpy as np
import matplotlib.pyplot as plt
from io import BytesIO
import base64
from django.shortcuts import render

# Load the existing model
model = load_model(os.path.join(current_dir, 'Model', 'skin_disease_model.h5'), compile=False)
# Ensure the model expects the correct input shape
# Assume the model expects (100, 100, 3) as per the error message

# Define the class names
class_names = ["Acne", "Melasma", "Eczema", "Psoriasis", "Rashes"]

def temp1(request):
    # Access the stored predictions and metrics from the session
    rf_accuracy = request.session.get('random_forest_accuracy')
    rf_f1 = request.session.get('random_forest_f1')
    
    nb_accuracy = request.session.get('naive_bayes_accuracy')
    nb_f1 = request.session.get('naive_bayes_f1')
    
    dt_accuracy = request.session.get('decision_tree_accuracy')
    dt_f1 = request.session.get('decision_tree_f1')
    
    knn_accuracy = request.session.get('knn_accuracy')
    knn_f1 = request.session.get('knn_f1')

    # Define the paths for the test dataset
    test_data_dir = "/dataset/Skin dataset/Skin dataset"
    
    # Prepare the data generator for the test set
    test_datagen = ImageDataGenerator(rescale=1.0/255.0)
    test_generator = test_datagen.flow_from_directory(
        test_data_dir,
        target_size=(100, 100),  # Ensure this matches your model's expected input size
        batch_size=32,
        class_mode='categorical',
        shuffle=False
    )
    
    # Predict the labels for the test set
    predictions = model.predict(test_generator)
    predicted_classes = np.argmax(predictions, axis=1)
    
    # Extract true classes from the generator
    true_classes = test_generator.classes
    
    # Calculate model accuracy and F1 score
    model_accuracy = accuracy_score(true_classes, predicted_classes)
    model_f1 = f1_score(true_classes, predicted_classes, average='weighted')
    
    # Format model accuracy and F1 score
    formatted_accuracy = "{:.2f}".format(model_accuracy * 100)  # Convert to percentage format with 2 decimal places
    formatted_f1 = "{:.2f}".format(model_f1 * 100)  # Convert to percentage format with 2 decimal places
    
    stored_predicted_class = request.session.get('predicted_class')
    stored_confidence = request.session.get('confidence')
    final_prediction = request.session.get('final_prediction')  # Retrieve the final prediction
    print("Retrieved Session Data: ", stored_predicted_class, stored_confidence, final_prediction)
    
    # Calculate proposed accuracy and F1 score
    proposed_accuracy = (rf_accuracy + nb_accuracy + dt_accuracy + knn_accuracy) / 4
    proposed_f1 = (rf_f1 + nb_f1 + dt_f1 + knn_f1) / 4
    
    # Append proposed accuracy and F1 score to the lists
    labels = ['Random Forest', 'Naive Bayes', 'Decision Tree', 'KNN', 'Model', 'Proposed']
    accuracy_scores = [rf_accuracy, nb_accuracy, dt_accuracy, knn_accuracy, model_accuracy, proposed_accuracy]
    f1_scores = [rf_f1, nb_f1, dt_f1, knn_f1, model_f1, proposed_f1]
    
    x = np.arange(len(labels))
    
    # Plot for Accuracy
    fig, ax = plt.subplots()
    ax.bar(x, accuracy_scores, color=['blue', 'orange', 'green', 'red', 'orange', 'purple'])  # Add purple color for Proposed
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_xlabel('Algorithms')
    ax.set_ylabel('Accuracy')
    ax.set_title('Accuracy Comparison')
    
    # Save the Accuracy plot to a bytes object
    buffer_accuracy = BytesIO()
    plt.savefig(buffer_accuracy, format='png')
    buffer_accuracy.seek(0)
    accuracy_plot_data_uri = base64.b64encode(buffer_accuracy.getvalue()).decode('utf-8')
    plt.close()
    
    # Plot for F1 Score
    fig, ax = plt.subplots()
    ax.bar(x, f1_scores, color=['blue', 'orange', 'green', 'red', 'orange', 'purple'])  # Add purple color for Proposed
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_xlabel('Algorithms')
    ax.set_ylabel('F1 Score')
    ax.set_title('F1 Score Comparison')
    
    # Save the F1 Score plot to a bytes object
    buffer_f1 = BytesIO()
    plt.savefig(buffer_f1, format='png')
    buffer_f1.seek(0)
    f1_plot_data_uri = base64.b64encode(buffer_f1.getvalue()).decode('utf-8')
    
    # Format the model accuracy
    formatted_accuracy = "{:.2f}".format(model_accuracy * 100)
    
    # Pass the plot data URIs and model metrics to the template
    context = {
        'predicted_class': stored_predicted_class,
        'confidence': stored_confidence,
        'final_prediction': final_prediction,
        'accuracy_plot_data_uri': accuracy_plot_data_uri,
        'f1_plot_data_uri': f1_plot_data_uri,
        'model_accuracy': formatted_accuracy,
        'model_f1': formatted_f1
    }
    
    return render(request, 'compare.html', context)
