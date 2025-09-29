# app.py
from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

# ========================
# 🔹 Cấu hình Database
# ========================
# Render Free Tier: SQLite file sẽ lưu trong project folder (không ổn định nếu app restart)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///chatbot.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# ========================
# 🔹 Model FAQ
# ========================
class FAQ(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.String(200), unique=True, nullable=False)
    answer = db.Column(db.String(500), nullable=False)

# ========================
# 🔹 Khởi tạo DB (chỉ chạy 1 lần khi deploy)
# ========================
with app.app_context():
    db.create_all()

# ========================
# 🔹 Trang chính chatbot
# ========================
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_msg = request.json.get("message", "").lower()
    faq = FAQ.query.filter(FAQ.question.ilike(f"%{user_msg}%")).first()
    if faq:
        reply = faq.answer
    else:
        reply = "Xin lỗi, mình chưa có câu trả lời cho câu hỏi này 😅"
    return jsonify({"reply": reply})

# ========================
# 🔹 Admin: Quản lý FAQ
# ========================
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        q = request.form["question"]
        a = request.form["answer"]
        new_faq = FAQ(question=q, answer=a)
        db.session.add(new_faq)
        db.session.commit()
        return redirect(url_for("admin"))

    # Tìm kiếm & phân trang
    search = request.args.get("search", "")
    page = request.args.get("page", 1, type=int)
    per_page = 5

    query = FAQ.query
    if search:
        query = query.filter(FAQ.question.ilike(f"%{search}%"))

    faqs = query.paginate(page=page, per_page=per_page, error_out=False)
    return render_template("admin.html", faqs=faqs, search=search)

# ========================
# 🔹 Sửa FAQ
# ========================
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_faq(id):
    faq = FAQ.query.get_or_404(id)
    if request.method == "POST":
        faq.question = request.form["question"]
        faq.answer = request.form["answer"]
        db.session.commit()
        return redirect(url_for("admin"))
    return render_template("edit.html", faq=faq)

# ========================
# 🔹 Xóa FAQ
# ========================
@app.route("/delete/<int:id>")
def delete_faq(id):
    faq = FAQ.query.get_or_404(id)
    db.session.delete(faq)
    db.session.commit()
    return redirect(url_for("admin"))

# ========================
# 🔹 Chạy server
# ========================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
