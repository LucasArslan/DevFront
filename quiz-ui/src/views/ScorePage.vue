<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import quizApiService from '@/services/QuizApiService';
import participationStorageService from '@/services/ParticipationStorageService';
import ScoreBoard from '@/components/ScoreBoard.vue';

const router = useRouter();

const playerName = ref('');
const playerScore = ref(null);
const quizSize = ref(0);
const registeredScores = ref([]);
const loading = ref(true);
const apiError = ref('');

const feedbackMessage = computed(() => {
  if (playerScore.value === null || quizSize.value === 0) return '';
  const ratio = playerScore.value / quizSize.value;
  if (ratio === 1) return 'Score parfait, bravo !';
  if (ratio >= 0.7) return 'Très bon résultat !';
  if (ratio >= 0.5) return 'Pas mal, encore un effort pour atteindre le top !';
  return "Ce n'est qu'un début, retentez votre chance !";
});

const playerRank = computed(() => {
  if (playerScore.value === null || registeredScores.value.length === 0) return null;
  const sorted = [...registeredScores.value].sort((a, b) => b.score - a.score);
  const index = sorted.findIndex(
    (entry) => entry.playerName === playerName.value && entry.score === playerScore.value,
  );
  return index !== -1 ? index + 1 : null;
});

onMounted(async () => {
  const storedName = participationStorageService.getPlayerName();
  const storedScore = participationStorageService.getParticipationScore();

  // Si on arrive sur /score sans avoir terminé de partie
  if (!storedName || storedScore === null) {
    router.push('/');
    return;
  }

  playerName.value = storedName;
  playerScore.value = storedScore;

  try {
    const res = await quizApiService.getQuizInfo();
    quizSize.value = res.data.size;
    registeredScores.value = res.data.scores;
  } catch {
    apiError.value = "Impossible de récupérer le classement (l'API Flask tourne bien ?).";
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div class="score-page">
    <section class="box result-card">
      <h1>Votre score</h1>
      <p class="player-label">Bravo {{ playerName }} !</p>

      <div class="score-display">
        <span class="score-value">{{ playerScore }}</span>
        <span v-if="quizSize > 0" class="score-total"> / {{ quizSize }}</span>
      </div>

      <p v-if="feedbackMessage" class="feedback">{{ feedbackMessage }}</p>

      <p v-if="playerRank !== null" class="rank-info">
        Classement :
        <strong>{{ playerRank }}{{ playerRank === 1 ? 'er' : 'e' }}</strong>
        sur {{ registeredScores.length }}
      </p>

      <div class="result-actions">
        <router-link to="/new-quiz" class="btn btn-primary">Rejouer</router-link>
        <router-link to="/" class="btn">Retour à l'accueil</router-link>
      </div>
    </section>

    <section class="box">
      <h2>Classement général</h2>

      <p v-if="loading" class="loading-txt">Chargement du classement...</p>

      <div v-else-if="apiError" class="error-box">
        {{ apiError }}
      </div>

      <ScoreBoard
        v-else
        :scores="registeredScores"
        :total-questions="quizSize"
        :current-player="playerName"
        :current-score="playerScore"
      />
    </section>
  </div>
</template>

<style scoped>
.score-page {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.result-card {
  text-align: center;
  padding: 28px 24px;
}

.result-card h1 {
  font-size: 26px;
  margin-bottom: 6px;
}

.player-label {
  color: #4b5563;
  font-size: 16px;
  margin-bottom: 14px;
}

.score-display {
  margin: 10px 0 12px;
}

.score-value {
  font-size: 48px;
  font-weight: 700;
  color: #2563eb;
}

.score-total {
  font-size: 26px;
  color: #6b7280;
}

.feedback {
  font-size: 16px;
  color: #1f2937;
  margin-bottom: 8px;
}

.rank-info {
  font-size: 15px;
  color: #4b5563;
  margin-bottom: 20px;
}

.result-actions {
  display: flex;
  justify-content: center;
  gap: 12px;
  flex-wrap: wrap;
}

.loading-txt {
  color: #6b7280;
}
</style>

