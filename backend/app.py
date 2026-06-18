import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import numpy as np

app = Flask(__name__)
CORS(app)

BASE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(BASE, "ttt_model.pkl")

print(PATH)

try:
    model = joblib.load(PATH)
except Exception as e:
    print(e)
    model = None

@app.route("/predict", methods=["POST"])
def predict_move():
    data = request.get_json()
    board_state = data.get("board")
    
    if not model:
        return jsonify({"error": "Model not trained yet"}), 500

    probabilities = model.predict_proba([board_state])[0]
    
    best_cell_order = np.argsort(probabilities)[::-1] 

    final_move = None
    for cell_index in best_cell_order:
        if board_state[cell_index] == 0:
            final_move = int(cell_index)
            break
            
            
    if final_move is None:
        final_move = board_state.index(0)

    return jsonify({"ai_move": final_move})

if __name__ == "__main__":
    app.run(port=5000, debug=True)