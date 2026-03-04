from flask_cors import CORS
import os
from pipeline import run_pipeline_api
from flask import Flask, request, jsonify, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
import pymysql

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  #输入自己的mysql密码
    'database': 'lung_db',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}
app = Flask(__name__)
CORS(app)  # 允许 Vue 跨域请求

# 配置上传和静态资源路径
UPLOAD_FOLDER = 'uploads'
STATIC_FOLDER = 'static'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(STATIC_FOLDER, exist_ok=True)


@app.route('/predict', methods=['POST'])
def predict():
    if 'file' not in request.files:
        return jsonify({"success": False, "error": "没有文件上传"}), 400

    file = request.files['file']
    # 保存上传的文件
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    try:
        # 获取前端传来的 user_id
        user_id = request.form.get('user_id')

        result = run_pipeline_api(file_path)

        if result.get('success'):
            # --- [数据库持久化逻辑] ---
            try:
                # 建立连接
                connection = pymysql.connect(**DB_CONFIG)
                with connection.cursor() as cursor:
                    sql = """
                        INSERT INTO diagnosis_records 
                        (patient_id, file_type, diagnosis_result, probability, report_url, user_id) 
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """

                    cursor.execute(sql, (
                        file.filename,
                        file.filename.split('.')[-1],
                        result['diagnosis'],
                        result['probability'],
                        result['report_url'],
                        user_id
                    ))
                # 提交事务
                connection.commit()
                connection.close()
                print(f"✅ 诊断结果已成功同步至数据库 (User ID: {user_id})")
            except Exception as e:
                print(f"❌ 数据库写入报错: {e}")

        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ================= 认证模块 (Auth) =================

@app.route('/register', methods=['POST'])
def register():
    """ 用户注册接口 """
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"success": False, "message": "用户名或密码不能为空"}), 400

    try:
        conn = pymysql.connect(**DB_CONFIG)
        with conn.cursor() as cursor:
            # 1. 检查用户名是否已存在
            cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
            if cursor.fetchone():
                return jsonify({"success": False, "message": "该用户名已被注册"}), 400

            # 2. 密码加密 (Hash) -
            hashed_password = generate_password_hash(password)

            # 3. 插入新用户
            sql = "INSERT INTO users (username, password) VALUES (%s, %s)"
            cursor.execute(sql, (username, hashed_password))

        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "注册成功！"})

    except Exception as e:
        print(f"❌ 注册失败: {e}")
        return jsonify({"success": False, "message": "服务器内部错误"}), 500


@app.route('/login', methods=['POST'])
def login():
    """ 用户登录接口 """
    data = request.json
    username = data.get('username')
    password = data.get('password')

    try:
        conn = pymysql.connect(**DB_CONFIG)
        with conn.cursor() as cursor:
            # 1. 查找用户
            sql = "SELECT id, username, password FROM users WHERE username = %s"
            cursor.execute(sql, (username,))
            user = cursor.fetchone()

        conn.close()

        # 2. 验证密码 (将输入的密码加密后与数据库比对)
        if user and check_password_hash(user['password'], password):
            return jsonify({
                "success": True,
                "message": "登录成功",
                "user_id": user['id'],
                "username": user['username']
            })
        else:
            return jsonify({"success": False, "message": "用户名或密码错误"}), 401

    except Exception as e:
        print(f"❌ 登录失败: {e}")
        return jsonify({"success": False, "message": "登录验证出错"}), 500



@app.route('/get_history', methods=['POST'])
def get_history():
    """ 获取当前用户的历史诊断记录 """
    data = request.json
    user_id = data.get('user_id')

    if not user_id:
        return jsonify({"success": False, "message": "未提供用户ID"}), 400

    try:
        conn = pymysql.connect(**DB_CONFIG)
        with conn.cursor() as cursor:
            sql = """
                SELECT id, patient_id, file_type, diagnosis_result, probability, report_url, created_at 
                FROM diagnosis_records 
                WHERE user_id = %s 
                ORDER BY created_at DESC
            """
            cursor.execute(sql, (user_id,))
            records = cursor.fetchall()

            for record in records:
                if record['created_at']:
                    record['created_at'] = record['created_at'].strftime('%Y-%m-%d %H:%M:%S')

        conn.close()
        return jsonify({"success": True, "history": records})

    except Exception as e:
        print(f"❌ 获取历史记录失败: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

# 让 Vue 能通过 URL 访问生成的 PNG 报告图
@app.route('/static/<filename>')
def get_static(filename):
    return send_from_directory(STATIC_FOLDER, filename)


# ================= 历史记录管理模块 =================

@app.route('/delete_record', methods=['POST'])
def delete_record():
    """ 删除单条历史记录 """
    data = request.json
    record_id = data.get('record_id')

    if not record_id:
        return jsonify({"success": False, "message": "ID不能为空"}), 400

    try:
        conn = pymysql.connect(**DB_CONFIG)
        with conn.cursor() as cursor:
            # 执行删除
            sql = "DELETE FROM diagnosis_records WHERE id = %s"
            cursor.execute(sql, (record_id,))

        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "删除成功"})

    except Exception as e:
        print(f"❌ 删除失败: {e}")
        return jsonify({"success": False, "message": "数据库删除出错"}), 500


@app.route('/clear_history', methods=['POST'])
def clear_history():
    """ 清空当前用户的所有记录 """
    data = request.json
    user_id = data.get('user_id')

    if not user_id:
        return jsonify({"success": False, "message": "用户ID不能为空"}), 400

    try:
        conn = pymysql.connect(**DB_CONFIG)
        with conn.cursor() as cursor:
            # 根据 user_id 删除所有
            sql = "DELETE FROM diagnosis_records WHERE user_id = %s"
            cursor.execute(sql, (user_id,))

        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "历史记录已清空"})

    except Exception as e:
        print(f"❌ 清空失败: {e}")
        return jsonify({"success": False, "message": "数据库操作出错"}), 500

if __name__ == '__main__':
    # 启动后端服务，监听 5000 端口
    app.run(host='0.0.0.0', port=5000, debug=True)