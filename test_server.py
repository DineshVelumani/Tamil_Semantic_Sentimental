"""Simple Flask test"""
from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return "Server is running!"

if __name__ == '__main__':
    print("Starting test server...")
    app.run(host='0.0.0.0', port=5000, debug=False)
    print("Server exited")
