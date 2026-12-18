<script setup>
import { ref, onMounted } from 'vue';
import quizApiService from '@/services/QuizApiService';
import ScoreBoard from '@/components/ScoreBoard.vue';

const registeredScores = ref([]);
const quizSize = ref(0);
const loading = ref(true);
const apiError = ref('');

async function loadQuizInfo() {
  loading.value = true;
  apiError.value = '';

  try {
    const res = await quizApiService.getQuizInfo();
    quizSize.value = res.data.size;
    registeredScores.value = res.data.scores;
  } catch {
    apiError.value = "Impossible de récupérer les infos du quiz (l'API Flask tourne bien ?).";
  } finally {
    loading.value = false;
  }
}

onMounted(async () => {
  await loadQuizInfo();
});
</script>

<template>
  <div class="home">
    <section class="box intro">
      <h1>Quiz Développement Web Full-Stack</h1>
      <p>
        Testez vos bases en HTTP, Vue.js, Flask et SQL sur un quiz de
        <strong>{{ quizSize }}</strong> questions.
      </p>

      <div class="actions">
        <router-link v-if="quizSize > 0" to="/new-quiz" class="btn btn-primary">
          Démarrer le quiz !
        </router-link>
        <p v-else-if="!loading && !apiError" class="info-vide">
          Aucune question n'est encore configurée dans le quiz.
        </p>
      </div>
    </section>

    <section class="box scores-section">
      <div class="scores-top">
        <h2>Meilleurs scores</h2>
        <button class="btn btn-outline" :disabled="loading" @click="loadQuizInfo">
          Rafraîchir
        </button>
      </div>

      <p v-if="loading" class="loading-txt">Chargement...</p>

      <div v-else-if="apiError" class="error-box">
        {{ apiError }}
      </div>

      <ScoreBoard v-else :scores="registeredScores" :total-questions="quizSize" />
    </section>
  </div>
</template>

<style scoped>
.home {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.intro h1 {
  font-size: 26px;
  margin-bottom: 10px;
}

.intro p {
  color: #4b5563;
  margin-bottom: 18px;
}

.info-vide {
  color: #6b7280;
  font-style: italic;
}

.scores-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.scores-top h2 {
  font-size: 20px;
  margin-bottom: 0;
}

.loading-txt {
  color: #6b7280;
}
</style>
