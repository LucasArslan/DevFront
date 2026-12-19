<script setup>
import { ref, watch } from 'vue';

const props = defineProps({
  fileDataUrl: {
    type: String,
    default: '',
  },
});

const emit = defineEmits(['file-change']);

const preview = ref(props.fileDataUrl);
const fileError = ref('');
const inputRef = ref(null);

// Limite du cahier des charges (on garde une marge pour le reste du JSON)
const MAX_IMAGE_BYTES = 700 * 1024;

watch(
  () => props.fileDataUrl,
  (newVal) => {
    preview.value = newVal;
  },
);

function onFileSelected(event) {
  const file = event.target.files?.[0];
  fileError.value = '';

  if (!file) return;

  if (!file.type.startsWith('image/')) {
    fileError.value = 'Merci de sélectionner un fichier image.';
    return;
  }

  if (file.size > MAX_IMAGE_BYTES) {
    fileError.value = 'Image trop lourde (max ~700 Ko pour respecter la limite API de 1 Mo).';
    if (inputRef.value) inputRef.value.value = '';
    return;
  }

  const reader = new FileReader();
  reader.onload = () => {
    preview.value = reader.result;
    emit('file-change', reader.result);
  };
  reader.onerror = () => {
    fileError.value = "Impossible de lire le fichier image.";
  };
  reader.readAsDataURL(file);
}

function clearImage() {
  preview.value = '';
  fileError.value = '';
  if (inputRef.value) inputRef.value.value = '';
  emit('file-change', '');
}
</script>

<template>
  <div class="image-upload">
    <div class="upload-controls">
      <input
        ref="inputRef"
        type="file"
        accept="image/*"
        class="file-input"
        @change="onFileSelected"
      />
      <button v-if="preview" type="button" class="btn btn-outline" @click="clearImage">
        Retirer l'image
      </button>
    </div>

    <p v-if="fileError" class="file-error">{{ fileError }}</p>

    <div v-if="preview" class="preview-box">
      <img :src="preview" alt="Aperçu de l'image" class="preview-img" />
    </div>
  </div>
</template>

<style scoped>
.image-upload {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.upload-controls {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.file-input {
  font-size: 14px;
}

.file-error {
  color: #b91c1c;
  font-size: 13px;
  margin-bottom: 0;
}

.preview-box {
  margin-top: 4px;
}

.preview-img {
  max-width: 100%;
  max-height: 180px;
  border-radius: 6px;
  border: 1px solid #e5e7eb;
}
</style>
