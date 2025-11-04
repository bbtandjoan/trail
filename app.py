import os
import psycopg2
from flask import Flask, request, send_from_directory, g

app = Flask(__name__)

# 从 Render 的环境变量中获取数据库连接字符串
DATABASE_URL = os.environ.get('DATABASE_URL')

def get_db():
    """
    打开一个新的数据库连接（如果当前请求中还没有的话）。
    """
    if 'db' not in g:
        # Render 上的 PostgreSQL 默认需要 SSL
        g.db = psycopg2.connect(DATABASE_URL, sslmode='require') 
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    """
    在请求结束时自动关闭数据库连接。
    """
    db = g.pop('db', None)
    if db is not None:
        db.close()

@app.route('/')
def home():
    """
    当用户访问根目录时，发送你的 HTML 问卷文件。
    """
    # 这会从你项目的根目录提供 'sycophancy_ai.html'
    return send_from_directory('.', 'sycophancy_ai.html')

@app.route('/submit-survey', methods=['POST'])
def submit_survey():
    """
    处理从 HTML 表单 POST 过来的数据。
    """
    try:
        # 从表单中获取数据。
        # ！！重要！！
        # 把 'question1', 'question2' 换成你 HTML 表单里
        # <input> 或 <select> 标签的 'name' 属性！
        question1 = request.form.get('question1')
        question2 = request.form.get('question2')
        # ... 为你的所有问题添加 .get() ...
        
        # 获取数据库连接
        conn = get_db()
        cur = conn.cursor()
        
        # (重要!) 你需要先在 Render 的数据库里创建这个表
        # 你可以先取消下面这行注释，运行一次来创建表，然后再注释掉
        # cur.execute('CREATE TABLE IF NOT EXISTS responses (id SERIAL PRIMARY KEY, q1 TEXT, q2 TEXT);')
        
        # 将数据插入数据库
        # 注意：这里的 'responses', 'q1', 'q2' 必须和你的数据库表/列名一致
        cur.execute(
            'INSERT INTO responses (q1, q2) VALUES (%s, %s)',
            (question1, question2)
        )
        
        # 提交事务（保存更改）
        conn.commit()
        
        # 关闭游标
        cur.close()
        
        return '问卷提交成功！感谢您的参与。'

    except Exception as e:
        # 打印错误到 Render 的日志，方便你调试
        print(f"数据库操作失败: {e}")
        # (重要) 回滚事务，防止数据损坏
        conn.rollback() 
        return '服务器出错，数据未能保存，请稍后再试。', 500

# Gunicorn 会自动寻找 'app' 对象，所以不需要 app.run()