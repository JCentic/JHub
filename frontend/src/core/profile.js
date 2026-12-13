import { reactive } from 'vue'
import { request, requestFile } from './api'

const PROFILE = '/api/v1/profile'

// Addresses of the loaded pictures. null means none was chosen.
export const pictures = reactive({ picture: null, cover: null })
const loadedIds = { picture: null, cover: null }

async function show(ids) {
  for (const slot of ['picture', 'cover']) {
    if (ids[slot] === loadedIds[slot]) continue
    const url = ids[slot] ? URL.createObjectURL(await requestFile(`${PROFILE}/${slot}`)) : null
    if (pictures[slot]) URL.revokeObjectURL(pictures[slot])
    pictures[slot] = url
    loadedIds[slot] = ids[slot]
  }
}

export async function loadPictures() {
  await show(await request('GET', PROFILE))
}

export async function changePicture(slot, file) {
  const form = new FormData()
  form.append('file', file)
  await show(await request('PUT', `${PROFILE}/${slot}`, form))
}
