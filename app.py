from flask import Flask, jsonify

from repository import UserRepository
from service import UserService

repository = UserRepository()
service = UserService(repository)

app = Flask(__name__)


@app.route("/users", methods=["GET"])
def get_users():
    users = service.get_all_users()
    return jsonify(users), 200


@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user, error = service.get_user(user_id)
    if error:
        return jsonify({"error": error}), 404
    return jsonify(user), 200


if __name__ == "__main__":
    app.run(debug=True)
