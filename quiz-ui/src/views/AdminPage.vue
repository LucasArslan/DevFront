<script setup>
import { ref, onMounted } from 'vue';
import quizApiService from '@/services/QuizApiService';
import QuestionForm from '@/components/QuestionForm.vue';

const TOKEN_STORAGE_KEY = 'adminToken';

const token = ref(window.localStorage.getItem(TOKEN_STORAGE_KEY) || '');
const password = ref('');
const loginError = ref('');
const loggingIn = ref(false);

const mode = ref('list'); // 'list' | 'create' | 'edit'
const questions = ref([]);
const editedQuestion = ref(null);
const loading = ref(false);
const saving = ref(false);
const pageError = ref('');
const successMessage = ref('');

function showSuccess(msg) {
  successMessage.value = msg;
  setTimeout(() => {
    if (successMessage.value === msg) {
      successMessage.value = '';
    }
  }, 3000);
}

function handleLogout() {
  token.value = '';
  window.localStorage.removeItem(TOKEN_STORAGE_KEY);
  mode.value = 'list';
  editedQuestion.value = null;
  pageError.value = '';
}

function handleApiError(err, fallbackMsg) {
  if (err?.response?.status === 401) {
    handleLogout();
    loginError.value = 'Session expirée ou non autorisée. Merci de vous reconnecter.';
    return;
  }
  pageError.value = fallbackMsg;
}

async function submitLogin() {
  loginError.value = '';
  if (!password.value) {
    loginError.value = 'Merci de saisir le mot de passe administrateur.';
    return;
  }

  loggingIn.value = true;
  try {
    const res = await quizApiService.login(password.value);
    token.value = res.data.token;
    window.localStorage.setItem(TOKEN_STORAGE_KEY, token.value);
    password.value = '';
    await loadQuestions();
  } catch (err) {
    if (err?.response?.status === 401) {
      loginError.value = 'Mot de passe incorrect.';
    } else {
      loginError.value = "Impossible de joindre l'API (Flask tourne bien ?).";
    }
  } finally {
    loggingIn.value = false;
  }
}

async function loadQuestions() {
  loading.value = true;
  pageError.value = '';

  try {
    const infoRes = await quizApiService.getQuizInfo();
    const size = infoRes.data.size;
    const loaded = [];

    for (let pos = 1; pos <= size; pos += 1) {
      const qRes = await quizApiService.getQuestion(pos);
      loaded.push(qRes.data);
    }

    questions.value = loaded;
  } catch (err) {
    handleApiError(err, 'Impossible de charger la liste des questions.');
  } finally {
    loading.value = false;
  }
}

function openCreateForm() {
  editedQuestion.value = null;
  pageError.value = '';
  mode.value = 'create';
}

function openEditForm(question) {
  editedQuestion.value = question;
  pageError.value = '';
  mode.value = 'edit';
}

function cancelForm() {
  mode.value = 'list';
  editedQuestion.value = null;
  pageError.value = '';
}

async function handleSaveQuestion(questionData) {
  saving.value = true;
  pageError.value = '';

  try {
    if (mode.value === 'create') {
      await quizApiService.createQuestion(questionData, token.value);
      showSuccess('Question ajoutée avec succès.');
    } else if (mode.value === 'edit' && editedQuestion.value) {
      await quizApiService.updateQuestion(editedQuestion.value.id, questionData, token.value);
      showSuccess('Question modifiée avec succès.');
    }

    mode.value = 'list';
    editedQuestion.value = null;
    await loadQuestions();
  } catch (err) {
    handleApiError(err, "Erreur lors de l'enregistrement de la question.");
  } finally {
    saving.value = false;
  }
}

async function handleDeleteQuestion(question) {
  if (!window.confirm(`Supprimer la question ${question.position} (« ${question.title} ») ?`)) {
    return;
  }

  pageError.value = '';
  try {
    await quizApiService.deleteQuestion(question.id, token.value);
    showSuccess('Question supprimée.');
    await loadQuestions();
  } catch (err) {
    handleApiError(err, 'Erreur lors de la suppression de la question.');
  }
}

async function handleDeleteAllQuestions() {
  if (!window.confirm('Supprimer TOUTES les questions du quiz ? Cette action est irréversible.')) {
    return;
  }

  pageError.value = '';
  try {
    await quizApiService.deleteAllQuestions(token.value);
    showSuccess('Toutes les questions ont été supprimées.');
    await loadQuestions();
  } catch (err) {
    handleApiError(err, 'Erreur lors de la suppression des questions.');
  }
}

async function handleDeleteAllParticipations() {
  if (!window.confirm('Effacer TOUS les scores enregistrés ?')) {
    return;
  }

  pageError.value = '';
  try {
    await quizApiService.deleteAllParticipations(token.value);
    showSuccess('Tous les scores ont été effacés.');
  } catch (err) {
    handleApiError(err, 'Erreur lors de la suppression des scores.');
  }
}

onMounted(async () => {
  if (token.value) {
    await loadQuestions();
  }
});
</script>

<template>
  <div class="admin-page">
    <!-- Formulaire de connexion admin -->
    <section v-if="!token" class="box login-card">
      <h1>Administration</h1>
      <p class="subtitle">Connectez-vous avec le mot de passe administrateur :</p>

      <form class="login-form" @submit.prevent="submitLogin">
        <label for="admin-pwd">Mot de passe</label>
        <input
          id="admin-pwd"
          v-model="password"
          type="password"
          placeholder="Mot de passe admin"
          autocomplete="current-password"
        />

        <p v-if="loginError" class="error-box">{{ loginError }}</p>

        <div class="login-actions">
          <button type="submit" class="btn btn-primary" :disabled="loggingIn">
            {{ loggingIn ? 'Connexion...' : 'Se connecter' }}
          </button>
          <router-link to="/" class="btn">Retour</router-link>
        </div>
      </form>
    </section>

    <!-- Interface d'administration authentifiée -->
    <template v-else>
      <section class="box admin-header">
        <div>
          <h1>Administration du quiz</h1>
          <p class="subtitle-sm">
            {{ questions.length }} question{{ questions.length > 1 ? 's' : '' }} enregistrée{{
              questions.length > 1 ? 's' : ''
            }}
          </p>
        </div>

        <div class="admin-actions">
          <button
            v-if="mode === 'list'"
            type="button"
            class="btn btn-primary"
            @click="openCreateForm"
          >
            + Nouvelle question
          </button>
          <button
            type="button"
            class="btn btn-outline"
            @click="handleDeleteAllParticipations"
          >
            Effacer les scores
          </button>
          <button type="button" class="btn btn-danger-outline" @click="handleDeleteAllQuestions">
            Tout supprimer
          </button>
          <button type="button" class="btn" @click="handleLogout">Déconnexion</button>
        </div>
      </section>

      <p v-if="successMessage" class="success-box">{{ successMessage }}</p>
      <p v-if="pageError" class="error-box">{{ pageError }}</p>

      <!-- Mode création / édition -->
      <QuestionForm
        v-if="mode === 'create' || mode === 'edit'"
        :initial-question="mode === 'edit' ? editedQuestion : null"
        :max-position="mode === 'create' ? questions.length + 1 : Math.max(questions.length, 1)"
        :saving="saving"
        @save="handleSaveQuestion"
        @cancel="cancelForm"
      />

      <!-- Mode liste -->
      <section v-else class="box">
        <h2>Questions du quiz</h2>

        <p v-if="loading" class="loading-txt">Chargement des questions...</p>

        <p v-else-if="questions.length === 0" class="empty-txt">
          Aucune question pour l'instant. Cliquez sur « + Nouvelle question » pour commencer.
        </p>

        <div v-else class="questions-list">
          <article v-for="q in questions" :key="q.id" class="question-item">
            <div class="item-pos">{{ q.position }}</div>

            <img v-if="q.image" :src="q.image" :alt="q.title" class="item-thumb" />

            <div class="item-content">
              <h3>{{ q.title }}</h3>
              <p>{{ q.text }}</p>
              <span class="item-meta">
                {{ q.possibleAnswers ? q.possibleAnswers.length : 0 }} réponses
              </span>
            </div>

            <div class="item-actions">
              <button type="button" class="btn btn-outline" @click="openEditForm(q)">
                Modifier
              </button>
              <button
                type="button"
                class="btn btn-danger-outline"
                @click="handleDeleteQuestion(q)"
              >
                Supprimer
              </button>
            </div>
          </article>
        </div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.admin-page {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.login-card {
  max-width: 460px;
  margin: 20px auto;
}

.login-card h1 {
  font-size: 24px;
  margin-bottom: 6px;
}

.subtitle {
  color: #4b5563;
  margin-bottom: 18px;
}

.subtitle-sm {
  color: #6b7280;
  font-size: 14px;
  margin-bottom: 0;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.login-form label {
  font-size: 14px;
  font-weight: 500;
}

.login-form input {
  padding: 10px 12px;
  font-size: 15px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
}

.login-actions {
  display: flex;
  gap: 10px;
  margin-top: 6px;
}

.admin-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
}

.admin-header h1 {
  font-size: 22px;
  margin-bottom: 2px;
}

.admin-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.btn-danger-outline {
  background: #fff;
  border: 1px solid #fca5a5;
  color: #b91c1c;
  padding: 6px 12px;
  font-size: 14px;
}

.btn-danger-outline:hover {
  background: #fef2f2;
}

.success-box {
  background: #ecfdf5;
  border: 1px solid #a7f3d0;
  color: #065f46;
  padding: 10px 14px;
  border-radius: 6px;
  margin-bottom: 0;
}

.loading-txt,
.empty-txt {
  color: #6b7280;
  margin-bottom: 0;
}

.questions-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.question-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  background: #f9fafb;
  flex-wrap: wrap;
}

.item-pos {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: #2563eb;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 14px;
  flex-shrink: 0;
}

.item-thumb {
  width: 84px;
  height: 46px;
  object-fit: cover;
  border-radius: 4px;
  border: 1px solid #e5e7eb;
  flex-shrink: 0;
}

.item-content {
  flex: 1;
  min-width: 200px;
}

.item-content h3 {
  font-size: 16px;
  margin-bottom: 2px;
}

.item-content p {
  font-size: 14px;
  color: #4b5563;
  margin-bottom: 2px;
}

.item-meta {
  font-size: 12px;
  color: #6b7280;
}

.item-actions {
  display: flex;
  gap: 8px;
}
</style>
