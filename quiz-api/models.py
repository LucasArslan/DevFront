class PossibleAnswer:
    def __init__(self, text, is_correct, answer_id=None):
        self.id = answer_id
        self.text = text
        self.is_correct = bool(is_correct)

    def to_json(self):
        result = {
            "text": self.text,
            "isCorrect": self.is_correct
        }
        if self.id is not None:
            result["id"] = self.id
        return result

    @staticmethod
    def from_json(data):
        if not isinstance(data, dict) or "text" not in data or "isCorrect" not in data:
            raise ValueError("Format de réponse invalide")
        if not isinstance(data["text"], str) or not isinstance(data["isCorrect"], bool):
            raise ValueError("Types des champs de réponse invalides")

        return PossibleAnswer(
            text=data["text"],
            is_correct=data["isCorrect"],
            answer_id=data.get("id")
        )


class Question:
    def __init__(self, title, text, image, position, possible_answers=None, question_id=None):
        self.id = question_id
        self.title = title
        self.text = text
        self.image = image
        self.position = position
        self.possible_answers = possible_answers if possible_answers is not None else []

    def to_json(self):
        result = {
            "position": self.position,
            "title": self.title,
            "text": self.text,
            "image": self.image,
            "possibleAnswers": [answer.to_json() for answer in self.possible_answers]
        }
        if self.id is not None:
            result["id"] = self.id
        return result

    @staticmethod
    def from_json(data):
        if not isinstance(data, dict):
            raise ValueError("Données JSON de question manquantes")

        for field in ("position", "title", "text"):
            if field not in data:
                raise KeyError(f"Champ obligatoire manquant : {field}")

        position = data["position"]
        title = data["title"]
        text = data["text"]
        image = data.get("image", "")
        raw_answers = data.get("possibleAnswers", [])

        if type(position) is not int or not isinstance(title, str) or not isinstance(text, str):
            raise ValueError("Types invalides dans la question")
        if not isinstance(image, str) or not isinstance(raw_answers, list):
            raise ValueError("Format d'image ou de réponses invalide")

        answers = [PossibleAnswer.from_json(item) for item in raw_answers]

        # Évite les doublons dans les réponses proposées pour une même question
        seen_texts = set()
        for ans in answers:
            if ans.text in seen_texts:
                raise ValueError(
                    "Deux réponses ne peuvent pas avoir le même texte")
            seen_texts.add(ans.text)

        return Question(
            title=title,
            text=text,
            image=image,
            position=position,
            possible_answers=answers,
            question_id=data.get("id")
        )


class Participation:
    def __init__(self, player_name, score, date, participation_id=None):
        self.id = participation_id
        self.player_name = player_name
        self.score = score
        self.date = date

    def to_json(self):
        return {
            "playerName": self.player_name,
            "score": self.score,
            "date": self.date
        }
