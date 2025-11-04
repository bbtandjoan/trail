from flask import Flask, request
import sqlite3
import os

app = Flask(__name__)

# 初始化数据库
def init_db():
    conn = sqlite3.connect('survey.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            age INTEGER,
            ai_use TEXT
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def home():
    return "问卷服务器运行正常"

@app.route('/save', methods=['POST'])
def save_response():
    data = request.json
    conn = sqlite3.connect('survey.db')
    c = conn.cursor()
    c.execute("INSERT INTO responses (name, age, ai_use) VALUES (?, ?, ?)",
              (data['name'], data['age'], data['ai_use']))
    conn.commit()
    conn.close()
    return "问卷提交成功！"

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)