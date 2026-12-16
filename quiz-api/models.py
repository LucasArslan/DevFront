class Question:
    def __init__(
        self,
        title: str,
        text: str,
        image: str,
        position: int,
        possible_answers=None,
        question_id=None,
    ):
        self.id = question_id
        self.title = title
        self.text = text
        self.image = image
        self.position = position
        self.possible_answers = possible_answers if possible_answers is not None else []

    def to_json(self) -> dict:
        data = {
            "position": self.position,
            "title": self.title,
            "text": self.text,
            "image": self.image,
            "possibleAnswers": self.possible_answers,
        }
        if self.id is not None:
            data["id"] = self.id
        return data

    @classmethod
    def from_json(cls, data: dict) -> "Question":
        return cls(
            question_id=data.get("id"),
            position=data["position"],
            title=data["title"],
            text=data["text"],
            image=data.get("image", ""),
            possible_answers=data.get("possibleAnswers", []),
        )
