class RuleEngine:
    def match_route(self, interests: list[str], duration_hours: float, group_type: str, season: str) -> dict | None:
        raise NotImplementedError


class CFEngine:
    def train(self, behavior_data: list[dict]) -> None:
        raise NotImplementedError

    def recommend(self, user_profile: dict, top_n: int = 10) -> list[str]:
        raise NotImplementedError


class RouteGenerator:
    def generate(self, stops: list[str], duration_hours: float, preferences: dict) -> dict:
        raise NotImplementedError


class UserProfiler:
    def build_profile(self, user_id: int, interaction_history: list[dict]) -> dict:
        raise NotImplementedError
