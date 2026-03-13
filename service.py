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

    def get_all_users(self):
        users = self.repository.get_all()
        return [self._user_to_response(u) for u in users]

    def get_user(self, user_id):
        user = self.repository.get_by_id(user_id)
        if user is None:
            return None, "User not found"
        return self._user_to_response(user), None
