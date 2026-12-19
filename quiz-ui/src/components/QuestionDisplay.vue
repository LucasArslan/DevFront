<script setup>
defineProps({
  question: {
    type: Object,
    required: true,
  },
});

const emit = defineEmits(['question-answered']);

function selectAnswer(index) {
  // L'API attend une position de réponse qui commence à 1 (pas 0)
  emit('question-answered', index + 1);
}
</script>

<template>
  <div class="box question-card">
    <h1 class="question-title">{{ question.title }}</h1>
    <p class="question-text">{{ question.text }}</p>

    <div v-if="question.image" class="image-wrapper">
      <img :src="question.image" :alt="question.title" class="question-image" />
    </div>

    <div class="answers-list">
      <button
        v-for="(answer, index) in question.possibleAnswers"
        :key="answer.id ?? index"
        type="button"
        class="answer-btn"
        @click="selectAnswer(index)"
      >
        <span class="answer-index">{{ index + 1 }}</span>
        <span class="answer-text">{{ answer.text }}</span>
      </button>
    </div>
  </div>
</template>

<style scoped>
.question-card {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.question-title {
  font-size: 22px;
  margin-bottom: 0;
}

.question-text {
  font-size: 16px;
  color: #374151;
  margin-bottom: 0;
}

.image-wrapper {
  text-align: center;
  margin: 6px 0;
}

.question-image {
  max-width: 100%;
  max-height: 280px;
  border-radius: 6px;
  border: 1px solid #e5e7eb;
}

.answers-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-top: 6px;
}

.answer-btn {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  padding: 12px 14px;
  text-align: left;
  font-size: 15px;
  color: #1f2937;
  background-color: #f9fafb;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  cursor: pointer;
}

.answer-btn:hover {
  background-color: #eff6ff;
  border-color: #2563eb;
}

.answer-index {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 26px;
  height: 26px;
  flex-shrink: 0;
  border-radius: 50%;
  background-color: #e5e7eb;
  color: #374151;
  font-size: 13px;
  font-weight: 600;
}

.answer-btn:hover .answer-index {
  background-color: #2563eb;
  color: #ffffff;
}

.answer-text {
  flex: 1;
}
</style>
