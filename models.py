class GameInfo:
    def __init__(self, name: str, idx: int, owners: list[str]):
        self.name = name
        self.idx = idx
        self.owners = owners

    def is_user_owner(self, user_name: str) -> bool:
        return user_name in self.owners