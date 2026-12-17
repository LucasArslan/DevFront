class PossibleAnswer:
    def __init__(self, text: str, is_correct: bool, answer_id=None):
        self.id = answer_id
        self.text = text
        self.is_correct = bool(is_correct)

    def to_json(self) -> dict:
        data = {
            "text": self.text,
            "isCorrect": self.is_correct,
        }
        if self.id is not None:
            data["id"] = self.id
        return data

    @classmethod
    def from_json(cls, data: dict) -> "PossibleAnswer":
        if not isinstance(data, dict):
            raise ValueError("Invalid answer payload")
        if "text" not in data or "isCorrect" not in data:
            raise KeyError("Missing answer fields")
        if not isinstance(data["text"], str) or not isinstance(data["isCorrect"], bool):
            raise ValueError("Invalid answer field types")
        return cls(
            answer_id=data.get("id"),
            text=data["text"],
            is_correct=data["isCorrect"],
        )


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
        self.possible_answers = (
            possible_answers if possible_answers is not None else []
        )

    def to_json(self) -> dict:
        data = {
            "position": self.position,
            "title": self.title,
            "text": self.text,
            "image": self.image,
            "possibleAnswers": [
                ans.to_json() if isinstance(ans, PossibleAnswer) else ans
                for ans in self.possible_answers
            ],
        }
        if self.id is not None:
            data["id"] = self.id
        return data

    @classmethod
    def from_json(cls, data: dict) -> "Question":
        if not isinstance(data, dict):
            raise ValueError("Invalid question payload")
        position = data["position"]
        title = data["title"]
        text = data["text"]
        image = data.get("image", "")
        raw_answers = data.get("possibleAnswers", [])

        if (
            not isinstance(position, int)
            or isinstance(position, bool)
            or not isinstance(title, str)
            or not isinstance(text, str)
            or not isinstance(image, str)
            or not isinstance(raw_answers, list)
        ):
            raise ValueError("Invalid question field types")

        answers = [PossibleAnswer.from_json(a) for a in raw_answers]
        # Avoid duplicate answer texts within the same question
        texts = [a.text for a in answers]
        if len(texts) != len(set(texts)):
            raise ValueError("Duplicate possible answers are not allowed")

        return cls(
            question_id=data.get("id"),
            position=position,
            title=title,
            text=text,
            image=image,
            possible_answers=answers,
        )


class ParticipationResult:
    def __init__(self, player_name: str, score: int, date: str, participation_id=None):
        self.id = participation_id
        self.player_name = player_name
        self.score = score
        self.date = date

    def to_json(self) -> dict:
        return {
            "playerName": self.player_name,
            "score": self.score,
            "date": self.date,
        }
