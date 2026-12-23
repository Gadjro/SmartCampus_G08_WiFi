export class VoiceNarrator {
  constructor(mixer) {
    this.mixer = mixer;
    this.enabled = true;
    this.lastBeatKey = null;
    this.currentAudio = null;
  }

  stop() {
    if (this.currentAudio) {
      this.currentAudio.pause();
      this.currentAudio = null;
    }
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    this.mixer?.setDucked(false);
  }

  speakBeat(sceneCode, beatIdx, beat) {
    if (!this.enabled || !beat) return;
    const key = `${sceneCode}_B${beatIdx + 1}`;
    if (key === this.lastBeatKey) return;
    this.lastBeatKey = key;
    this.stop();

    const audioUrl = `public/audio/voix_${key}.mp3`;
    const audio = new Audio(audioUrl);
    this.currentAudio = audio;

    audio.onplay = () => this.mixer?.setDucked(true);
    audio.onended = () => this.mixer?.setDucked(false);
    audio.onerror = () => {
      // Instant browser French TTS fallback if studio MP3 hasn't been generated yet
      this.speakBrowser(beat.voice, beat.speaker);
    };
    audio.play().catch(() => {
      this.speakBrowser(beat.voice, beat.speaker);
    });
  }

  speakBrowser(text, speaker = 'Tracy') {
    if (!this.enabled || !('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = 'fr-FR';
    utter.rate = speaker === 'Tracy' ? 1.07 : 1.01;
    utter.pitch = speaker === 'Tracy' ? 1.12 : 0.96;
    utter.onstart = () => this.mixer?.setDucked(true);
    utter.onend = () => this.mixer?.setDucked(false);
    window.speechSynthesis.speak(utter);
  }

  reset() {
    this.lastBeatKey = null;
    this.stop();
  }
}
