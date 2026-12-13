import { ref } from 'vue'

// The last change, with a way to take it back: {text, undo} or null.
export const notice = ref(null)
