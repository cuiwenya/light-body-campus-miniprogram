from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import pymysql
from dbutils.pooled_db import PooledDB
from config import Config
import openai

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# ---------- 数据库连接池 ----------
class DB:
    _pool = None
    @classmethod
    def get_connection(cls):
        if cls._pool is None:
            cls._pool = PooledDB(
                creator=pymysql,
                maxconnections=10,
                host=Config.MYSQL_HOST,
                port=Config.MYSQL_PORT,
                user=Config.MYSQL_USER,
                password=Config.MYSQL_PASSWORD,
                database=Config.MYSQL_DB,
                charset='utf8mb4'
            )
        return cls._pool.connection()

# ---------- DeepSeek AI ----------
openai.api_key = Config.DEEPSEEK_API_KEY
openai.api_base = Config.DEEPSEEK_BASE_URL

def call_deepseek(prompt):
    # ---------- 临时模拟 AI（因 DeepSeek 余额不足） ----------
    # 以后充值后删掉下面模拟部分，恢复原来调用 openai 的代码
    if '校园生活助手，请用亲切的语气回答' in prompt:
        # 这是 AI 咨询
        return '你好呀！我是校园帮帮小助手，很高兴为你服务~'
    
    if '校园任务助手。用户说了一句话' in prompt:
        # 这是一句话生成任务
        text = prompt.split('用户的话：“')[1].split('”')[0] if '用户的话：“' in prompt else ''
        # 简单模拟：返回固定 JSON（实际可根据 text 简单提取）
        import json
        # 简单提取：第一句作为标题，检测关键词
        if '快递' in text:
            title = '帮忙取快递'
            description = '请帮忙取一下快递'
            reward = 5
            location = '菜鸟驿站'
            tags = '取快递,跑腿'
        elif '图书馆' in text or '还书' in text:
            title = '图书馆还书'
            description = '帮忙把书还到图书馆'
            reward = 5
            location = '图书馆'
            tags = '还书,图书'
        elif '带饭' in text or '食堂' in text:
            title = '食堂带饭'
            description = '帮忙从食堂带饭'
            reward = 8
            location = '食堂'
            tags = '带饭,餐饮'
        else:
            title = text[:15] if len(text) > 15 else text
            description = text[:50] if len(text) > 50 else text
            reward = 5
            location = '校内'
            tags = '跑腿'
        return json.dumps({
            'title': title,
            'description': description,
            'reward': reward,
            'location': location,
            'tags': tags
        }, ensure_ascii=False)
    
    # 其他情况原样返回空
    return None
    # ---------- 模拟结束 ----------
# ---------- 登录 ----------
@app.route('/api/login', methods=['POST'])
def login():
    user_id = 1
    conn = DB.get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT id FROM user WHERE id = %s", (user_id,))
            if not cursor.fetchone():
                cursor.execute("INSERT INTO user (id, openid, nickname) VALUES (%s, %s, %s)",
                               (user_id, 'fixed_openid', '测试用户'))
                conn.commit()
        return jsonify({'code': 0, 'msg': 'success', 'data': {'user_id': user_id}})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)})
    finally:
        conn.close()

# ---------- 一句话生成完整任务 ----------
@app.route('/api/ai/suggest_full', methods=['POST'])
def ai_suggest_full():
    data = request.get_json()
    text = data.get('text', '')
    if not text:
        return jsonify({'code': 400, 'msg': '请输入描述'})
    prompt = f"""你是一个校园任务助手。用户说了一句话，请从中提取任务信息，并返回JSON格式，包含以下字段：
    title: 简洁标题（≤15字）
    description: 补充说明，如果用户没细说可以合理推测，50字以内
    reward: 建议酬劳（单位元，只能是数字，如5）
    location: 推荐地点（如菜鸟驿站、教学楼、食堂等）
    tags: 任务标签（多个用逗号分隔，不超过3个）
    
    用户的话：“{text}”
    
    请直接返回JSON，不要有其他文字。"""
    result = call_deepseek(prompt)
    if not result:
        return jsonify({'code': 500, 'msg': 'AI 服务异常'})
    try:
        if '```' in result:
            result = result.split('```')[1]
            if result.startswith('json'):
                result = result[4:]
        suggest = json.loads(result)
        return jsonify({'code': 0, 'data': suggest})
    except Exception as e:
        return jsonify({'code': 500, 'msg': 'AI 格式错误', 'raw': result})

# ---------- AI 咨询对话 ----------
@app.route('/api/ai/chat', methods=['POST'])
def ai_chat():
    data = request.get_json()
    question = data.get('question', '')
    if not question:
        return jsonify({'code': 400, 'msg': '请输入问题'})
    prompt = f"你是一个校园生活助手，请用亲切的语气回答用户的问题。问题：{question}"
    answer = call_deepseek(prompt)
    if not answer:
        return jsonify({'code': 500, 'msg': 'AI 回答失败'})
    return jsonify({'code': 0, 'data': {'answer': answer}})

# ---------- 任务列表 ----------
@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    user_id = request.args.get('user_id')
    user_lat = request.args.get('lat')
    user_lng = request.args.get('lng')

    # 尝试转换为浮点数
    try:
        user_lat = float(user_lat) if user_lat else None
        user_lng = float(user_lng) if user_lng else None
    except:
        user_lat = user_lng = None

    conn = DB.get_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            # 查询所有待接单任务（包含经纬度）
            sql = """
                SELECT t.id, t.title, t.description, t.reward, t.location,
                       t.status, t.created_at, t.tags,
                       t.publisher_lat, t.publisher_lng,
                       u.nickname as publisher_name
                FROM task t LEFT JOIN user u ON t.publisher_id = u.id
                WHERE t.status = 0
            """
            if user_lat is not None and user_lng is not None:
                # 如果有位置，附加距离计算
                sql = """
                    SELECT t.id, t.title, t.description, t.reward, t.location,
                           t.status, t.created_at, t.tags,
                           t.publisher_lat, t.publisher_lng,
                           u.nickname as publisher_name,
                           (6371000 * acos(cos(radians(%s)) * cos(radians(t.publisher_lat)) 
                           * cos(radians(t.publisher_lng) - radians(%s)) 
                           + sin(radians(%s)) * sin(radians(t.publisher_lat)))) AS distance
                    FROM task t LEFT JOIN user u ON t.publisher_id = u.id
                    WHERE t.status = 0
                    ORDER BY distance ASC
                """
                cursor.execute(sql, (user_lat, user_lng, user_lat))
            else:
                # 无位置，保持原有逻辑（按创建时间倒序）
                sql += " ORDER BY t.created_at DESC"
                cursor.execute(sql)

            tasks = cursor.fetchall()

            # 如果用户有偏好标签，并且没有提供位置，则采用偏好排序（覆盖原有逻辑）
            if user_id and (user_lat is None or user_lng is None):
                cursor.execute("SELECT preference FROM user WHERE id = %s", (user_id,))
                user = cursor.fetchone()
                pref = json.loads(user['preference']) if user and user['preference'] else {}
                if pref:
                    for task in tasks:
                        score = 0
                        if task['tags']:
                            task_tags = [tag.strip() for tag in task['tags'].split(',') if tag.strip()]
                            for tag in task_tags:
                                score += pref.get(tag, 0)
                            task['match_score'] = score
                    tasks.sort(key=lambda x: x.get('match_score', 0), reverse=True)

            # 格式化距离字段，保留整数米
            for task in tasks:
                if 'distance' in task and task['distance'] is not None:
                    task['distance'] = round(task['distance'])
                else:
                    task['distance'] = None

            return jsonify({'code': 0, 'data': tasks})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)})
    finally:
        conn.close()
# ---------- 发布任务 ----------
@app.route('/api/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    user_id = data.get('user_id')
    if not user_id:
        return jsonify({'code': 401, 'msg': '请先登录'})
    title = data.get('title')
    description = data.get('description')
    reward = data.get('reward', 0)
    location = data.get('location')
    tags = data.get('tags', '')
    lat = data.get('lat')   # 新增
    lng = data.get('lng')   # 新增
    if not title:
        return jsonify({'code': 400, 'msg': '标题不能为空'})
    conn = DB.get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO task (publisher_id, title, description, reward, location, tags,
                                  publisher_lat, publisher_lng)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (user_id, title, description, reward, location, tags, lat, lng))
            conn.commit()
            return jsonify({'code': 0, 'msg': '发布成功', 'data': {'task_id': cursor.lastrowid}})
    except Exception as e:
        conn.rollback()
        return jsonify({'code': 500, 'msg': str(e)})
    finally:
        conn.close()
# ---------- 接单 ----------
@app.route('/api/tasks/<int:task_id>/take', methods=['POST'])
def take_task(task_id):
    data = request.get_json()
    user_id = data.get('user_id')
    if not user_id:
        return jsonify({'code': 401, 'msg': '请先登录'})
    conn = DB.get_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("SELECT publisher_id, tags, status FROM task WHERE id = %s", (task_id,))
            task = cursor.fetchone()
            if not task:
                return jsonify({'code': 404, 'msg': '任务不存在'})
            if task['status'] != 0:
                return jsonify({'code': 400, 'msg': '任务已被接单或已完成'})
            if task['publisher_id'] == user_id:
                return jsonify({'code': 400, 'msg': '不能接自己发布的任务'})
            cursor.execute("UPDATE task SET status = 1 WHERE id = %s", (task_id,))
            cursor.execute("INSERT INTO order_record (task_id, taker_id) VALUES (%s, %s)", (task_id, user_id))
            if task['tags']:
                tags = [t.strip() for t in task['tags'].split(',') if t.strip()]
                cursor.execute("SELECT preference FROM user WHERE id = %s", (user_id,))
                user = cursor.fetchone()
                pref = json.loads(user['preference']) if user and user['preference'] else {}
                for tag in tags:
                    pref[tag] = pref.get(tag, 0) + 1
                cursor.execute("UPDATE user SET preference = %s WHERE id = %s",
                               (json.dumps(pref, ensure_ascii=False), user_id))
            conn.commit()
            return jsonify({'code': 0, 'msg': '接单成功'})
    except Exception as e:
        conn.rollback()
        return jsonify({'code': 500, 'msg': str(e)})
    finally:
        conn.close()

# ---------- 申请完成 ----------
@app.route('/api/tasks/<int:task_id>/request_complete', methods=['POST'])
def request_complete(task_id):
    data = request.get_json()
    user_id = data.get('user_id')
    if not user_id:
        return jsonify({'code': 401, 'msg': '请先登录'})
    conn = DB.get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT status FROM task WHERE id = %s", (task_id,))
            task = cursor.fetchone()
            if not task or task[0] != 1:
                return jsonify({'code': 400, 'msg': '任务状态错误'})
            cursor.execute("SELECT id FROM order_record WHERE task_id = %s AND taker_id = %s AND status = 0", (task_id, user_id))
            if not cursor.fetchone():
                return jsonify({'code': 400, 'msg': '你没有进行中的接单'})
            cursor.execute("UPDATE task SET status = 3 WHERE id = %s", (task_id,))
            cursor.execute("UPDATE order_record SET status = 3 WHERE task_id = %s AND taker_id = %s", (task_id, user_id))
            conn.commit()
            return jsonify({'code': 0, 'msg': '已申请完成，等待发布者确认'})
    except Exception as e:
        conn.rollback()
        return jsonify({'code': 500, 'msg': str(e)})
    finally:
        conn.close()

# ---------- 确认完成 ----------
@app.route('/api/tasks/<int:task_id>/confirm_complete', methods=['POST'])
def confirm_complete(task_id):
    data = request.get_json()
    user_id = data.get('user_id')
    if not user_id:
        return jsonify({'code': 401, 'msg': '请先登录'})
    conn = DB.get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT publisher_id, status FROM task WHERE id = %s", (task_id,))
            task = cursor.fetchone()
            if not task or task[1] != 3:
                return jsonify({'code': 400, 'msg': '任务不在待确认状态'})
            if task[0] != user_id:
                return jsonify({'code': 403, 'msg': '只有发布者才能确认完成'})
            cursor.execute("UPDATE task SET status = 2 WHERE id = %s", (task_id,))
            cursor.execute("UPDATE order_record SET status = 1, completed_at = NOW() WHERE task_id = %s AND status = 3", (task_id,))
            conn.commit()
            return jsonify({'code': 0, 'msg': '任务已完成'})
    except Exception as e:
        conn.rollback()
        return jsonify({'code': 500, 'msg': str(e)})
    finally:
        conn.close()

# ---------- 我的任务 ----------
@app.route('/api/my/tasks', methods=['GET'])
def my_tasks():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'code': 401, 'msg': '请先登录'})
    conn = DB.get_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("SELECT id, title, description, reward, location, status, created_at FROM task WHERE publisher_id = %s", (user_id,))
            published = cursor.fetchall()
            cursor.execute("""
                SELECT t.id, t.title, t.description, t.reward, t.location, t.status,
                o.taken_at, o.status as order_status
                FROM order_record o JOIN task t ON o.task_id = t.id
                WHERE o.taker_id = %s
            """, (user_id,))
            taken = cursor.fetchall()
            return jsonify({'code': 0, 'data': {'published': published, 'taken': taken}})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)})
    finally:
        conn.close()

# ---------- 评价 ----------
@app.route('/api/evaluate', methods=['POST'])
def evaluate():
    data = request.get_json()
    user_id = data.get('user_id')
    if not user_id:
        return jsonify({'code': 401, 'msg': '请先登录'})
    task_id = data.get('task_id')
    to_user_id = data.get('to_user_id')
    rating = data.get('rating')
    comment = data.get('comment')
    if not all([task_id, to_user_id, rating]):
        return jsonify({'code': 400, 'msg': '参数不全'})
    conn = DB.get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT id FROM evaluation WHERE task_id = %s AND from_user_id = %s", (task_id, user_id))
            if cursor.fetchone():
                return jsonify({'code': 400, 'msg': '已评价过'})
            cursor.execute("INSERT INTO evaluation (task_id, from_user_id, to_user_id, rating, comment) VALUES (%s, %s, %s, %s, %s)",
                           (task_id, user_id, to_user_id, rating, comment))
            conn.commit()
            return jsonify({'code': 0, 'msg': '评价成功'})
    except Exception as e:
        conn.rollback()
        return jsonify({'code': 500, 'msg': str(e)})
    finally:
        conn.close()

# ---------- 协同过滤推荐 ----------
@app.route('/api/recommend/cf', methods=['GET'])
def cf_recommend():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'code': 401, 'msg': '未登录'})
    conn = DB.get_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("""
                SELECT DISTINCT t.tags FROM order_record o
                JOIN task t ON o.task_id = t.id
                WHERE o.taker_id = %s AND t.tags != ''
            """, (user_id,))
            rows = cursor.fetchall()
            user_tags = set()
            for row in rows:
                if row['tags']:
                    for tag in row['tags'].split(','):
                        user_tags.add(tag.strip())
            if not user_tags:
                return jsonify({'code': 0, 'data': []})
            cursor.execute("SELECT id, title, tags, reward, location FROM task WHERE status = 0 AND tags != ''")
            tasks = cursor.fetchall()
            scored = []
            for task in tasks:
                task_tags = set([t.strip() for t in task['tags'].split(',') if t.strip()])
                if not task_tags:
                    continue
                inter = len(user_tags & task_tags)
                union = len(user_tags | task_tags)
                sim = inter / union if union > 0 else 0
                if sim > 0:
                    scored.append({
                        'id': task['id'], 'title': task['title'],
                        'reward': task['reward'], 'location': task['location'],
                        'similarity': round(sim, 2)
                    })
            scored.sort(key=lambda x: x['similarity'], reverse=True)
            return jsonify({'code': 0, 'data': scored[:10]})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)})
    finally:
        conn.close()

# ---------- 地图位置上报 ----------
@app.route('/api/location/update', methods=['POST'])
def update_location():
    data = request.get_json()
    user_id = data.get('user_id')
    task_id = data.get('task_id')
    lat = data.get('lat')
    lng = data.get('lng')
    if not all([user_id, task_id, lat, lng]):
        return jsonify({'code': 400, 'msg': '参数不全'})
    conn = DB.get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT publisher_id FROM task WHERE id = %s", (task_id,))
            task = cursor.fetchone()
            if not task:
                return jsonify({'code': 404, 'msg': '任务不存在'})
            if task[0] == user_id:
                cursor.execute("UPDATE task SET publisher_lat=%s, publisher_lng=%s WHERE id=%s", (lat, lng, task_id))
            else:
                cursor.execute("UPDATE task SET taker_lat=%s, taker_lng=%s WHERE id=%s", (lat, lng, task_id))
            conn.commit()
            return jsonify({'code': 0, 'msg': '位置已上报'})
    except Exception as e:
        conn.rollback()
        return jsonify({'code': 500, 'msg': str(e)})
    finally:
        conn.close()

# ---------- 地图获取位置 ----------
@app.route('/api/location/<int:task_id>', methods=['GET'])
def get_location(task_id):
    conn = DB.get_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("SELECT publisher_lat, publisher_lng, taker_lat, taker_lng, status FROM task WHERE id = %s", (task_id,))
            task = cursor.fetchone()
            if not task:
                return jsonify({'code': 404, 'msg': '任务不存在'})
            return jsonify({
                'code': 0,
                'data': {
                    'publisher': {'lat': task['publisher_lat'], 'lng': task['publisher_lng']},
                    'taker': {'lat': task['taker_lat'], 'lng': task['taker_lng']},
                    'status': task['status']
                }
            })
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)})
    finally:
        conn.close()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
