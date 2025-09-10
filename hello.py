from flask import Flask
app = Flask(__name__)
@app.route('/')
def home():
    return "<h1>Loan approval application</h1>"

@app.route('/predict')
def predict():
    return "we will make a prediction here"