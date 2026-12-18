<script setup>
import { RouterLink, RouterView } from 'vue-router';
</script>

<template>
  <header class="topbar">
    <div class="topbar-content">
      <RouterLink to="/" class="site-title">FullStack Quiz</RouterLink>

      <nav class="nav-links">
        <RouterLink to="/">Accueil</RouterLink>
        <RouterLink to="/admin">Admin</RouterLink>
      </nav>
    </div>
  </header>

  <main class="container">
    <RouterView />
  </main>
</template>

<style scoped>
.topbar {
  background-color: #ffffff;
  border-bottom: 1px solid #dcdfe6;
}

.topbar-content {
  max-width: 900px;
  margin: 0 auto;
  padding: 14px 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.site-title {
  font-size: 19px;
  font-weight: 700;
  color: #111827;
  text-decoration: none;
}

.nav-links {
  display: flex;
  gap: 16px;
}

.nav-links a {
  text-decoration: none;
  color: #4b5563;
  font-weight: 500;
  padding: 4px 8px;
  border-radius: 4px;
}

.nav-links a:hover {
  color: #111827;
  background-color: #f3f4f6;
}

.nav-links a.router-link-exact-active {
  color: #2563eb;
  background-color: #eff6ff;
}

.container {
  max-width: 900px;
  margin: 28px auto;
  padding: 0 20px 40px;
}
</style>
