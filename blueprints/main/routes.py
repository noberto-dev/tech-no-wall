from flask import render_template

from blueprints.main import main_bp


@main_bp.route("/")
def home():
    return render_template("main/home.html")
