from flask import Flask, jsonify, request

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


@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json()
    if data is None:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    user, error = service.create_user(data)
    if error:
        return jsonify({"error": error}), 400
    return jsonify(user), 201


@app.route("/users/<int:user_id>", methods=["PATCH"])
def update_user(user_id):
    data = request.get_json()
    if data is None:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    user, error = service.update_user(user_id, data)
    if error == "User not found":
        return jsonify({"error": error}), 404
    if error:
        return jsonify({"error": error}), 400
    return jsonify(user), 200


@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    success, error = service.delete_user(user_id)
    if error:
        return jsonify({"error": error}), 404
    return "", 204


if __name__ == "__main__":
    app.run(debug=True)
