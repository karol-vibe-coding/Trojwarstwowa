from datetime import date


class UserRepository:
    def __init__(self):
        self._users = {}
        self._next_id = 1

    def get_all(self):
        return list(self._users.values())

    def get_by_id(self, user_id):
        return self._users.get(user_id)

    def add(self, first_name, last_name, birth_year, group):
        user = {
            "id": self._next_id,
            "firstName": first_name,
            "lastName": last_name,
            "birthYear": birth_year,
            "group": group,
        }
        self._users[self._next_id] = user
        self._next_id += 1
        return user

    def update(self, user_id, fields):
        user = self._users.get(user_id)
        if user is None:
            return None
        user.update(fields)
        return user

    def delete(self, user_id):
        return self._users.pop(user_id, None)
