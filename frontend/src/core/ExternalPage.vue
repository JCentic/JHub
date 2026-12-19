<!-- An added app, shown inside JHub. -->
<script setup>
defineProps({
  id: { type: String, required: true },
  name: { type: String, required: true },
})
</script>

<template>
  <iframe :src="`/apps/${id}/`" :title="name" allow="clipboard-write"></iframe>
</template>

<style scoped>
iframe {
  flex: 1;
  width: 100%;
  min-height: 0;
  margin-top: 16px;
  border: 0;
}
</style>
