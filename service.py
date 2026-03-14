from datetime import date

VALID_GROUPS = {"user", "premium", "admin"}


class UserService:
    def __init__(self, repository):
        self.repository = repository

    def _calculate_age(self, birth_year):
        return date.today().year - birth_year

    def _user_to_response(self, user):
        return {
            "id": user["id"],
            "firstName": user["firstName"],
            "lastName": user["lastName"],
            "age": self._calculate_age(user["birthYear"]),
            "group": user["group"],
        }

    def _validate_create_fields(self, data):
        required = ["firstName", "lastName", "birthYear", "group"]
        for field in required:
            if field not in data:
                return f"Missing field: {field}"

        if not isinstance(data["firstName"], str) or not data["firstName"].strip():
            return "firstName must be a non-empty string"

        if not isinstance(data["lastName"], str) or not data["lastName"].strip():
            return "lastName must be a non-empty string"

        if not isinstance(data["birthYear"], int):
            return "birthYear must be an integer"

        current_year = date.today().year
        if data["birthYear"] < 1900 or data["birthYear"] > current_year:
            return f"birthYear must be between 1900 and {current_year}"

        if data["group"] not in VALID_GROUPS:
            return f"group must be one of: {', '.join(VALID_GROUPS)}"

        return None

    def _validate_update_fields(self, data):
        if not data:
            return "No fields to update"

        allowed = {"firstName", "lastName", "birthYear", "group"}
        for key in data:
            if key not in allowed:
                return f"Unknown field: {key}"

        if "firstName" in data:
            if not isinstance(data["firstName"], str) or not data["firstName"].strip():
                return "firstName must be a non-empty string"

        if "lastName" in data:
            if not isinstance(data["lastName"], str) or not data["lastName"].strip():
                return "lastName must be a non-empty string"

        if "birthYear" in data:
            if not isinstance(data["birthYear"], int):
                return "birthYear must be an integer"
            current_year = date.today().year
            if data["birthYear"] < 1900 or data["birthYear"] > current_year:
                return f"birthYear must be between 1900 and {current_year}"

        if "group" in data:
            if data["group"] not in VALID_GROUPS:
                return f"group must be one of: {', '.join(VALID_GROUPS)}"

        return None

    def get_all_users(self):
        users = self.repository.get_all()
        return [self._user_to_response(u) for u in users]

    def get_user(self, user_id):
        user = self.repository.get_by_id(user_id)
        if user is None:
            return None, "User not found"
        return self._user_to_response(user), None

    def create_user(self, data):
        error = self._validate_create_fields(data)
        if error:
            return None, error

        user = self.repository.add(
            data["firstName"],
            data["lastName"],
            data["birthYear"],
            data["group"],
        )
        return self._user_to_response(user), None

    def update_user(self, user_id, data):
        if self.repository.get_by_id(user_id) is None:
            return None, "User not found"

        error = self._validate_update_fields(data)
        if error:
            return None, error

        user = self.repository.update(user_id, data)
        return self._user_to_response(user), None

    def delete_user(self, user_id):
        user = self.repository.delete(user_id)
        if user is None:
            return False, "User not found"
        return True, None
