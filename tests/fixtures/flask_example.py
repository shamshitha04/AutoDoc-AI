from flask import Flask, request, abort

app = Flask(__name__)


@app.route("/items/<item_id>", methods=["GET", "POST"])
def item(item_id):
    """Item endpoint."""
    if request.args.get("missing"):
        abort(404)
    return {"id": item_id}, 201


@app.route("/ping")
def ping():
    return "ok"
