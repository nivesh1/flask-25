from flask import Flask,request
import pickle


# Load the model correctly
with open('classifier.pkl', 'rb') as f:
    model = pickle.load(f)

app = Flask(__name__)

@app.route('/')
def home():
    return "<h1>Loan approval application</h1>"

@app.route('/predict', methods = ['POST','GET'])
def predict():
    if request.method == 'POST':
        request_data = request.get_json()
        if request_data['Gender'] =="Male":
            Gender = 0
        else:
            Gender = 1
        if request_data['Married'] =="Unmarried":
            Married = 0
        else:
            Married = 1
        ApplicantIncome = request_data['ApplicantIncome']
        LoanAmount = request_data['LoanAmount']
        Credit_History = request_data['Credit_History']
        result = model.predict([[Gender, Married, ApplicantIncome, LoanAmount, Credit_History]])
        if result == 0:
            pred = "Loan not approved"
        else:
            pred = "Loan approved"
        return {"loan approval status": pred}
    else:
        return "we will make a prediction here"