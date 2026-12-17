import hmac
import os

from flask import Flask, jsonify, render_template, request, session
from sqlalchemy import or_, text

from config import Config
from database import db
from routes.auth import auth
from routes.user import user
from routes.saved_news import saved_news
from models.article import Article
from models.user import User

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="public/static",
    static_url_path="/static",
)
app.config.from_object(Config)

if not app.config.get("SECRET_KEY"):
    app.logger.warning("SECRET_KEY is not configured; session-based features will not work securely.")

db.init_app(app)


@app.route("/")
def home():
    from data.data import get_interests

    category = request.args.get("category", type=int)
    q = request.args.get("q", "").strip()

    user_id = session.get("user_id")
    current_user = User.query.filter_by(id=user_id).first() if user_id else None
    saved_articles = (current_user.saved_articles or []) if current_user else []

    query = Article.query
    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(Article.title.ilike(like), Article.description.ilike(like))
        )

    articles = query.order_by(Article.published_at.desc()).all()

    if category:
        articles = [
            article for article in articles
            if article.interest_ids
            and category in [int(item) for item in article.interest_ids]
        ]

    return render_template(
        "home.html",
        articles=articles[:60],
        interests=get_interests(),
        selected_category=category,
        q=q,
        saved_articles=saved_articles,
    )


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/api/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({"status": "ok", "database": "connected", "service": "The AI Times"})
    except Exception:
        db.session.rollback()
        app.logger.exception("Database health check failed.")
        return jsonify({"status": "error", "database": "unavailable"}), 503


@app.route("/api/cron/fetch-news", methods=["GET", "POST"])
def cron_fetch_news():
    """ VercProtected daily task invoked byel Cron."""
    expected = app.config.get("CRON_SECRET")
    supplied = request.headers.get("Authorization", "")

    if not expected:
        app.logger.error("CRON_SECRET is not configured.")
        return jsonify({"success": False, "error": "Cron is not configured."}), 503

    if not hmac.compare_digest(supplied, f"Bearer {expected}"):
        return jsonify({"success": False, "error": "Unauthorized."}), 401

    from services.news_service import fetch_and_store_articles
    from services.notification_service import process_personalized_news

    try:
        count, fetched_articles = fetch_and_store_articles()
        process_personalized_news(fetched_articles)
        return jsonify({
            "success": True,
            "new_articles": count,
            "fetched_for_notifications": len(fetched_articles),
        })
    except Exception:
        app.logger.exception("Scheduled news fetch failed.")
        return jsonify({"success": False, "error": "News fetch failed. Check function logs."}), 500


app.register_blueprint(auth)
app.register_blueprint(user)
app.register_blueprint(saved_news)


if __name__ == "__main__":
    # Initialize tables separately with: python scripts/init_db.py
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
