from flask import Flask, request, jsonify
from db import get_db_connection
from scraper_service import scrape_and_store_company

app = Flask(__name__)

# getting company details (scrape if not in db)
@app.route("/company/<company_name>", methods=["GET"])
def get_company(company_name):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM companies WHERE company_name=%s", (company_name,))
    company = cursor.fetchone()

    if not company:
        scrape_and_store_company(company_name)
        cursor.execute("SELECT * FROM companies WHERE company_name=%s", (company_name,))
        company = cursor.fetchone()

    return jsonify(company)




# filter companies by name , follower , follower range with pagination
@app.route("/companies", methods=["GET"])
def filter_companies():
    min_f = request.args.get("min_followers", type=int)
    max_f = request.args.get("max_followers", type=int)
    industry = request.args.get("industry")
    name = request.args.get("name")

    page = request.args.get("page", 1, type=int)
    size = request.args.get("size", 10, type=int)
    offset = (page - 1) * size

    query = "SELECT * FROM companies WHERE 1=1"
    params = []

    if min_f is not None:
        query += " AND followers >= %s"
        params.append(min_f)
    if max_f is not None:
        query += " AND followers <= %s"
        params.append(max_f)
    if industry:
        query += " AND industry LIKE %s"
        params.append(f"%{industry}%")
    if name:
        query += " AND company_name LIKE %s"
        params.append(f"%{name}%")

    query += " ORDER BY followers DESC LIMIT %s OFFSET %s"
    params.extend([size, offset])

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(query, params)

    return jsonify({
        "page": page,
        "size": size,
        "companies": cursor.fetchall()
    })



# Get FOLLOWERS of a company (Employees) with pagination
@app.route("/company/<company_name>/followers", methods=["GET"])
def get_followers(company_name):
    page = request.args.get("page", 1, type=int)
    size = request.args.get("size", 10, type=int)
    offset = (page - 1) * size

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT ce.*
        FROM company_employees ce
        JOIN companies c ON ce.company_id = c.id
        WHERE c.company_name=%s
        LIMIT %s OFFSET %s
    """, (company_name, size, offset))

    return jsonify({
        "page": page,
        "size": size,
        "followers": cursor.fetchall()
    })



#  Get following (Similar companies by industry)
@app.route("/company/<company_name>/following", methods=["GET"])
def get_following(company_name):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT industry FROM companies WHERE company_name=%s", (company_name,))
    company = cursor.fetchone()

    if not company:
        return jsonify({"error": "Company not found"}), 404

    cursor.execute("""
        SELECT company_name, industry, followers
        FROM companies
        WHERE industry=%s AND company_name != %s
        LIMIT 10
    """, (company["industry"], company_name))

    return jsonify({
        "following": cursor.fetchall()
    })


# get recent posts 
@app.route("/company/<company_name>/posts", methods=["GET"])
def get_posts(company_name):
    limit = request.args.get("limit", 15, type=int)

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT cp.*
        FROM company_posts cp
        JOIN companies c ON cp.company_id = c.id
        WHERE c.company_name=%s
        ORDER BY cp.scraped_at DESC
        LIMIT %s
    """, (company_name, limit))

    return jsonify({
        "posts": cursor.fetchall()
    })



# Get COMMENTS for a Post with pagination
@app.route("/posts/<int:post_id>/comments", methods=["GET"])
def get_post_comments(post_id):
    page = request.args.get("page", 1, type=int)
    size = request.args.get("size", 10, type=int)
    offset = (page - 1) * size

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM post_comments
        WHERE post_id = %s
        ORDER BY scraped_at DESC
        LIMIT %s OFFSET %s
    """, (post_id, size, offset))

    return jsonify({
        "post_id": post_id,
        "page": page,
        "size": size,
        "comments": cursor.fetchall()
    })


if __name__ == "__main__":
    app.run(debug=True)
