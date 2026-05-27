import os
import pymysql
from pymysql.err import MySQLError
from flask import Flask, abort, render_template

app = Flask(__name__)


def get_db_connection():
    return pymysql.connect(
        host=os.getenv('DB_HOST', '127.0.0.1'),
        port=int(os.getenv('DB_PORT', '3307')),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', 'root123'),
        database=os.getenv('DB_NAME', 'testdb'),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.Cursor,
    )


# 容器內部使用 ctrl + /
    # return pymysql.connect(
    #     host=os.getenv('DB_HOST', 'mysql-container'),
    #     port=int(os.getenv('DB_PORT', '3306')), # 如果你是 docker-compose 對內 3307:3306，就改成預設 3306
    #     user=os.getenv('DB_USER', 'root'),
    #     password=os.getenv('DB_PASSWORD', 'root123'),
    #     database=os.getenv('DB_NAME', 'testdb'),
    #     charset="utf8mb4",
    #     cursorclass=pymysql.cursors.Cursor,  # 回傳 tuple
    # )


@app.route('/products', methods=['GET'])
def get_products():
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM Product')
        results = cursor.fetchall()

        if cursor.description:
            columns = [desc[0] for desc in cursor.description]
        else:
            columns = []

        return render_template('products.html', columns=columns, products=results)

    except MySQLError as exc:
        return f'Database error: {exc}', 500
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@app.route('/', methods=['GET'])
def root():
    return render_template('index.html')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8090, debug=True)
