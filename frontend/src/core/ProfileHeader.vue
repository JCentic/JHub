<!-- The cover and picture are placeholders until picture uploads exist. -->
<template>
  <header>
    <svg viewBox="0 0 640 150" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <rect width="640" height="150" fill="#22306b" />
      <circle cx="520" cy="30" r="90" fill="#3d7bff" />
      <circle cx="520" cy="30" r="52" fill="#7fa8ff" />
      <path d="M0 150 L150 60 L250 120 L360 40 L520 150Z" fill="#121a45" />
    </svg>
    <div class="profile">
      <span class="initials head" aria-hidden="true">JH</span>
      <span class="name head">JHub</span>
    </div>
  </header>
</template>

<style scoped>
svg {
  display: block;
  width: 100%;
  height: 150px;
  border-radius: 0 0 28px 28px;
}

.profile {
  display: flex;
  align-items: flex-end;
  gap: 16px;
  margin-top: -52px;
  padding: 0 24px;
  position: relative;
}

.initials {
  width: 112px;
  height: 112px;
  flex: none;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  border: 8px solid var(--bg);
  background: var(--accent);
  color: #fff;
  font-size: 38px;
}

.name {
  font-size: 28px;
  padding-bottom: 8px;
}
</style>
