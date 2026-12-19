<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import quizApiService from '@/services/QuizApiService';
import participationStorageService from '@/services/ParticipationStorageService';
import QuestionDisplay from '@/components/QuestionDisplay.vue';

const router = useRouter();

const currentQuestion = ref(null);
const currentQuestionPosition = ref(1);
const totalNumberOfQuestion = ref(0);
const selectedAnswers = ref([]);
const loading = ref(true);
const apiError = ref('');

async function loadQuestionByPosition(position) {
  loading.value = true;
  apiError.value = '';

  try {
    const res = await quizApiService.getQuestion(position);
    currentQuestion.value = res.data;
  } catch {
    apiError.value = 'Impossible de charger la question.';
  } finally {
    loading.value = false;
  }
}

async function endQuiz() {
  loading.value = true;
  apiError.value = '';

  const playerName = participationStorageService.getPlayerName() || 'Anonyme';

  try {
    const res = await quizApiService.submitParticipation(playerName, selectedAnswers.value);
    participationStorageService.saveParticipationScore(res.data.score);
    router.push('/score');
  } catch {
    apiError.value = "Erreur lors de l'envoi de vos réponses au serveur.";
    loading.value = false;
  }
}

async function answerClickedHandler(answerPosition) {
  selectedAnswers.value.push(answerPosition);

  if (currentQuestionPosition.value < totalNumberOfQuestion.value) {
    currentQuestionPosition.value += 1;
    await loadQuestionByPosition(currentQuestionPosition.value);
  } else {
    await endQuiz();
  }
}

onMounted(async () => {
  // Si quelqu'un arrive directement sur /questions sans passer par /new-quiz
  if (!participationStorageService.getPlayerName()) {
    router.push('/new-quiz');
    return;
  }

  try {
    const infoRes = await quizApiService.getQuizInfo();
    totalNumberOfQuestion.value = infoRes.data.size;

    if (totalNumberOfQuestion.value === 0) {
      apiError.value = "Aucune question n'est disponible pour le moment.";
      loading.value = false;
      return;
    }

    await loadQuestionByPosition(currentQuestionPosition.value);
  } catch {
    apiError.value = "Impossible de récupérer les infos du quiz (l'API Flask tourne bien ?).";
    loading.value = false;
  }
});
</script>

<template>
  <div class="questions-page">
    <div v-if="totalNumberOfQuestion > 0" class="progress-bar-header">
      <span>
        Question <strong>{{ currentQuestionPosition }}</strong> / {{ totalNumberOfQuestion }}
      </span>
      <router-link to="/" class="quit-link">Quitter</router-link>
    </div>

    <div v-if="totalNumberOfQuestion > 0" class="progress-track">
      <div
        class="progress-fill"
        :style="{ width: (currentQuestionPosition / totalNumberOfQuestion) * 100 + '%' }"
      ></div>
    </div>

    <p v-if="loading" class="box loading-txt">Chargement de la question...</p>

    <div v-else-if="apiError" class="box">
      <div class="error-box">{{ apiError }}</div>
      <div class="error-actions">
        <router-link to="/" class="btn">Retour à l'accueil</router-link>
      </div>
    </div>

    <QuestionDisplay
      v-else-if="currentQuestion"
      :question="currentQuestion"
      @question-answered="answerClickedHandler"
    />
  </div>
</template>

<style scoped>
.questions-page {
  display: flex;
  flex-direction: column;
  gap: 14px;
  max-width: 720px;
  margin: 0 auto;
}

.progress-bar-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 15px;
  color: #374151;
}

.quit-link {
  font-size: 14px;
  color: #6b7280;
  text-decoration: none;
}

.quit-link:hover {
  color: #111827;
  text-decoration: underline;
}

.progress-track {
  width: 100%;
  height: 8px;
  background-color: #e5e7eb;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background-color: #2563eb;
  transition: width 0.2s ease;
}

.loading-txt {
  color: #6b7280;
}

.error-actions {
  margin-top: 14px;
}
</style>
