<script setup>
import { ref, watch } from 'vue';
import ImageUpload from '@/components/ImageUpload.vue';

const props = defineProps({
  initialQuestion: {
    type: Object,
    default: null,
  },
  maxPosition: {
    type: Number,
    default: 1,
  },
  saving: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(['save', 'cancel']);

const position = ref(props.maxPosition);
const title = ref('');
const text = ref('');
const image = ref('');
const possibleAnswers = ref([
  { text: '', isCorrect: true },
  { text: '', isCorrect: false },
]);
const formError = ref('');

function fillForm(question) {
  if (!question) {
    position.value = props.maxPosition;
    title.value = '';
    text.value = '';
    image.value = '';
    possibleAnswers.value = [
      { text: '', isCorrect: true },
      { text: '', isCorrect: false },
    ];
    return;
  }

  position.value = question.position;
  title.value = question.title;
  text.value = question.text;
  image.value = question.image || '';
  possibleAnswers.value = (question.possibleAnswers || []).map((a) => ({
    text: a.text,
    isCorrect: Boolean(a.isCorrect),
  }));

  if (possibleAnswers.value.length === 0) {
    possibleAnswers.value = [
      { text: '', isCorrect: true },
      { text: '', isCorrect: false },
    ];
  }
}

watch(
  () => props.initialQuestion,
  (newQuestion) => {
    fillForm(newQuestion);
  },
  { immediate: true },
);

function setCorrectAnswer(selectedIndex) {
  possibleAnswers.value.forEach((ans, idx) => {
    ans.isCorrect = idx === selectedIndex;
  });
}

function addAnswer() {
  possibleAnswers.value.push({ text: '', isCorrect: false });
}

function removeAnswer(index) {
  if (possibleAnswers.value.length <= 2) return;
  const wasCorrect = possibleAnswers.value[index].isCorrect;
  possibleAnswers.value.splice(index, 1);
  if (wasCorrect && possibleAnswers.value.length > 0) {
    possibleAnswers.value[0].isCorrect = true;
  }
}

function onImageChange(dataUrl) {
  image.value = dataUrl;
}

function submitForm() {
  formError.value = '';

  const posNum = Number(position.value);
  if (!Number.isInteger(posNum) || posNum < 1 || posNum > props.maxPosition) {
    formError.value = `La position doit être un entier entre 1 et ${props.maxPosition}.`;
    return;
  }

  if (!title.value.trim() || !text.value.trim()) {
    formError.value = 'Le titre et l\'intitulé de la question sont obligatoires.';
    return;
  }

  const cleanedAnswers = possibleAnswers.value.map((a) => ({
    text: a.text.trim(),
    isCorrect: Boolean(a.isCorrect),
  }));

  if (cleanedAnswers.length < 2 || cleanedAnswers.some((a) => !a.text)) {
    formError.value = 'Merci de renseigner au moins 2 réponses non vides.';
    return;
  }

  const uniqueTexts = new Set(cleanedAnswers.map((a) => a.text));
  if (uniqueTexts.size !== cleanedAnswers.length) {
    formError.value = 'Deux réponses ne peuvent pas avoir exactement le même texte.';
    return;
  }

  if (!cleanedAnswers.some((a) => a.isCorrect)) {
    formError.value = 'Merci de sélectionner une bonne réponse.';
    return;
  }

  emit('save', {
    position: posNum,
    title: title.value.trim(),
    text: text.value.trim(),
    image: image.value,
    possibleAnswers: cleanedAnswers,
  });
}
</script>

<template>
  <form class="box question-form" @submit.prevent="submitForm">
    <h2>{{ initialQuestion ? 'Modifier la question' : 'Nouvelle question' }}</h2>

    <div class="field-row">
      <div class="field field-small">
        <label for="q-pos">Position (1 à {{ maxPosition }})</label>
        <input
          id="q-pos"
          v-model.number="position"
          type="number"
          min="1"
          :max="maxPosition"
        />
      </div>

      <div class="field field-grow">
        <label for="q-title">Titre</label>
        <input
          id="q-title"
          v-model="title"
          type="text"
          placeholder="Ex : Protocole HTTP"
        />
      </div>
    </div>

    <div class="field">
      <label for="q-text">Intitulé de la question</label>
      <textarea
        id="q-text"
        v-model="text"
        rows="3"
        placeholder="Posez votre question ici..."
      ></textarea>
    </div>

    <div class="field">
      <label>Image (optionnelle, Base64)</label>
      <ImageUpload :file-data-url="image" @file-change="onImageChange" />
    </div>

    <div class="field">
      <div class="answers-header">
        <label>Réponses possibles (cochez la bonne réponse)</label>
        <button type="button" class="btn btn-outline" @click="addAnswer">
          + Ajouter une réponse
        </button>
      </div>

      <div class="answers-editor">
        <div
          v-for="(ans, index) in possibleAnswers"
          :key="index"
          class="answer-row"
        >
          <input
            type="radio"
            name="correct-answer"
            :checked="ans.isCorrect"
            :title="'Marquer comme bonne réponse'"
            @change="setCorrectAnswer(index)"
          />
          <input
            v-model="ans.text"
            type="text"
            class="answer-input"
            :placeholder="`Réponse ${index + 1}`"
          />
          <button
            type="button"
            class="btn btn-outline"
            :disabled="possibleAnswers.length <= 2"
            @click="removeAnswer(index)"
          >
            Supprimer
          </button>
        </div>
      </div>
    </div>

    <p v-if="formError" class="error-box">{{ formError }}</p>

    <div class="form-actions">
      <button type="submit" class="btn btn-primary" :disabled="saving">
        {{ saving ? 'Enregistrement...' : 'Enregistrer' }}
      </button>
      <button type="button" class="btn" :disabled="saving" @click="emit('cancel')">
        Annuler
      </button>
    </div>
  </form>
</template>

<style scoped>
.question-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.question-form h2 {
  font-size: 20px;
  margin-bottom: 0;
}

.field-row {
  display: flex;
  gap: 14px;
  flex-wrap: wrap;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.field-small {
  width: 160px;
}

.field-grow {
  flex: 1;
  min-width: 220px;
}

.field label {
  font-size: 14px;
  font-weight: 500;
  color: #374151;
}

.field input[type='text'],
.field input[type='number'],
.field textarea {
  padding: 9px 12px;
  font-size: 15px;
  font-family: inherit;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  outline: none;
}

.field input:focus,
.field textarea:focus {
  border-color: #2563eb;
}

.answers-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.answers-editor {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.answer-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.answer-input {
  flex: 1;
  padding: 8px 12px;
  font-size: 15px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
}

.form-actions {
  display: flex;
  gap: 10px;
}
</style>
