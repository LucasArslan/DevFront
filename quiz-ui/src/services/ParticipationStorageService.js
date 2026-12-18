export default {
  clear() {
    window.localStorage.removeItem('playerName');
    window.localStorage.removeItem('participationScore');
  },

  savePlayerName(playerName) {
    window.localStorage.setItem('playerName', playerName);
  },

  getPlayerName() {
    return window.localStorage.getItem('playerName');
  },

  saveParticipationScore(participationScore) {
    window.localStorage.setItem('participationScore', participationScore);
  },

  getParticipationScore() {
    const val = window.localStorage.getItem('participationScore');
    return val !== null ? Number(val) : null;
  },
};
