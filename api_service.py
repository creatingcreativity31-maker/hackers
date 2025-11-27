# api_service.py
from flask import Flask, jsonify, request
import threading
def create_api(get_health,set_safety,get_safety):
    app=Flask(__name__)
    @app.get('/health')
    def h(): return jsonify(get_health())
    @app.post('/safety')
    def s(): 
        m=request.json.get("mode")
        set_safety(m)
        return jsonify({"mode":m})
    def run(): app.run(host="0.0.0.0",port=5000)
    threading.Thread(target=run,daemon=True).start()
