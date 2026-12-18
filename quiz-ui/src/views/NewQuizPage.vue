<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import participationStorageService from '@/services/ParticipationStorageService';

const router = useRouter();
const username = ref('');
const errMsg = ref('');

function launchNewQuiz() {
  const cleanName = username.value.trim();
  if (!cleanName) {
    errMsg.value = 'Merci de renseigner votre nom avant de commencer.';
    return;
  }

  errMsg.value = '';
  participationStorageService.clear();
  participationStorageService.savePlayerName(cleanName);
  router.push('/questions');
}
</script>

<template>
  <div class="box new-quiz-card">
    <h1>Nouvelle partie</h1>
    <p class="subtitle">Entrez votre prénom ou pseudo pour lancer le quiz :</p>

    <form class="player-form" @submit.prevent="launchNewQuiz">
      <label for="player-input">Nom du joueur</label>
      <input
        id="player-input"
        v-model="username"
        type="text"
        placeholder="Ex : Noah"
        autocomplete="off"
      />

      <p v-if="errMsg" class="msg-erreur">{{ errMsg }}</p>

      <div class="form-actions">
        <button type="submit" class="btn btn-primary">GO !</button>
        <router-link to="/" class="btn">Retour</router-link>
      </div>
    </form>
  </div>
</template>

<style scoped>
.new-quiz-card {
  max-width: 520px;
  margin: 20px auto;
}

.new-quiz-card h1 {
  font-size: 24px;
  margin-bottom: 8px;
}

.subtitle {
  color: #4b5563;
  margin-bottom: 20px;
}

.player-form {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.player-form label {
  font-weight: 500;
  font-size: 14px;
}

.player-form input {
  padding: 10px 12px;
  font-size: 15px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  outline: none;
}

.player-form input:focus {
  border-color: #2563eb;
}

.msg-erreur {
  color: #b91c1c;
  font-size: 14px;
  margin-bottom: 4px;
}

.form-actions {
  display: flex;
  gap: 10px;
  margin-top: 8px;
}
</style>
