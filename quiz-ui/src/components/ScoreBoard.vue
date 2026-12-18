<script setup>
import { computed } from 'vue';

const props = defineProps({
  scores: {
    type: Array,
    default: () => [],
  },
  totalQuestions: {
    type: Number,
    default: 0,
  },
  currentPlayer: {
    type: String,
    default: '',
  },
  currentScore: {
    type: Number,
    default: null,
  },
});

// On s'assure que le tableau reste trié du meilleur score au plus bas
const sortedScores = computed(() => {
  return [...props.scores].sort((a, b) => b.score - a.score);
});

const isCurrentRow = (item) => {
  if (!props.currentPlayer) return false;
  if (props.currentScore !== null) {
    return item.playerName === props.currentPlayer && item.score === props.currentScore;
  }
  return item.playerName === props.currentPlayer;
};
</script>

<template>
  <div v-if="sortedScores.length === 0" class="no-scores">
    Aucun score enregistré pour l'instant.
  </div>

  <table v-else class="scores-table">
    <thead>
      <tr>
        <th class="col-rank">#</th>
        <th>Joueur</th>
        <th>Date</th>
        <th class="col-score">Score</th>
      </tr>
    </thead>
    <tbody>
      <tr
        v-for="(scoreEntry, idx) in sortedScores"
        :key="idx"
        :class="{ highlight: isCurrentRow(scoreEntry) }"
      >
        <td class="col-rank">{{ idx + 1 }}</td>
        <td>{{ scoreEntry.playerName }}</td>
        <td class="col-date">{{ scoreEntry.date || '-' }}</td>
        <td class="col-score">
          <strong>{{ scoreEntry.score }}</strong>
          <span v-if="totalQuestions > 0"> / {{ totalQuestions }}</span>
        </td>
      </tr>
    </tbody>
  </table>
</template>

<style scoped>
.no-scores {
  color: #6b7280;
  padding: 16px 0;
}

.scores-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 15px;
}

.scores-table th,
.scores-table td {
  text-align: left;
  padding: 10px 12px;
  border-bottom: 1px solid #e5e7eb;
}

.scores-table th {
  font-weight: 600;
  color: #4b5563;
  background-color: #f9fafb;
}

.scores-table tbody tr:hover {
  background-color: #f9fafb;
}

.scores-table tbody tr.highlight {
  background-color: #eff6ff;
  font-weight: 600;
}

.col-rank {
  width: 50px;
  color: #6b7280;
}

.col-date {
  color: #6b7280;
  font-size: 13px;
}

.col-score {
  text-align: right;
  white-space: nowrap;
}
</style>
