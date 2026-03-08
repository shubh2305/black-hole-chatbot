from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from AIModel import AIModel

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

@app.route("/answer_query", methods=["POST"])
def answer_query():
  data = request.json
  model = AIModel()
  query = data.get("query")
  return jsonify({"answer": model.answer_query(query)})

@socketio.on('ask_query')
def test_message(message):
    model = AIModel()
    query = message.get("data")
    answer = model.answer_query(query)
    emit('send_response', {'data': answer})

@socketio.on('connect')
def test_connect():
    print('Client connected')
    # Handles the built-in 'connect' event
    emit('server_response', {'data': 'Backend connected'})

if __name__ == '__main__':
    # Use socketio.run() instead of app.run()
    socketio.run(app, debug=True)
