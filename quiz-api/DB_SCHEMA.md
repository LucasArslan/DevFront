# Schéma de la base de données SQLite (`quiz.db`)

![Schéma de la base de données](./db_schema.svg)

## Diagramme Entité-Association (Mermaid)

```mermaid
erDiagram
    Question ||--o{ PossibleAnswer : "possède (1..N)"

    Question {
        INTEGER id PK "AUTOINCREMENT"
        INTEGER position "NOT NULL (1..N)"
        TEXT title "NOT NULL"
        TEXT text "NOT NULL"
        TEXT image "NOT NULL (Base64)"
    }

    PossibleAnswer {
        INTEGER id PK "AUTOINCREMENT"
        INTEGER question_id FK "NOT NULL -> Question.id"
        INTEGER answer_order "NOT NULL (0..K-1)"
        TEXT text "NOT NULL"
        INTEGER is_correct "NOT NULL (0 ou 1)"
    }

    Participation {
        INTEGER id PK "AUTOINCREMENT"
        TEXT player_name "NOT NULL"
        INTEGER score "NOT NULL"
        TEXT date "NOT NULL (dd/MM/yyyy HH:mm:ss)"
    }
```

## Description des tables

| Table | Rôle | Clés & Contraintes |
| :--- | :--- | :--- |
| **`Question`** | Stocke les questions du quiz et leur position courante (`1..N`). | `id` (`PRIMARY KEY AUTOINCREMENT`) |
| **`PossibleAnswer`** | Stocke les réponses associées à chaque question dans leur ordre d'affichage (`answer_order`). | `id` (`PK`), `question_id` (`FOREIGN KEY -> Question(id)`) |
| **`Participation`** | Historise les scores obtenus par les joueurs avec la date formatée `dd/MM/yyyy HH:mm:ss`. | `id` (`PRIMARY KEY AUTOINCREMENT`) |
