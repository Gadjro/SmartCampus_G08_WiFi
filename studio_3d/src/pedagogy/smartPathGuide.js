export class SmartPathGuide {
  constructor(workshops, onStateChange) {
    this.workshops = workshops;
    this.onStateChange = onStateChange;
    this.currentIndex = 0;
    this.completed = new Set();
    this.feedback = null;
  }

  getCurrent() {
    return this.workshops[this.currentIndex] || this.workshops[0];
  }

  selectOption(opt, appState) {
    const step = this.getCurrent();
    // Apply choice live to the 3D & Motion simulation so the student sees the real cause & effect!
    if (step.param === 'channels24') appState.config.channels24 = opt.value;
    else if (step.param === 'dynamicVlan') appState.config.dynamicVlan = opt.value === '1';
    else if (step.param === 'apIsolate') appState.config.apIsolate = opt.value === '1';
    else if (step.param === 'firewallRule') appState.config.firewallRule = opt.value;
    else if (step.param === 'roamingKvr') appState.config.roamingKvr = opt.value === 'on';
    else if (step.param === 'radiusFailover') appState.config.radiusPrimaryUp = opt.value !== 'ha';

    appState.explainerMode = step.mode;
    appState.explainerKicker = `ATELIER GUIDÉ · ÉTAPE ${step.step}/6`;
    appState.explainerTitle = step.title;

    if (opt.correct) {
      this.completed.add(step.id);
      this.feedback = {
        type: 'success',
        message: opt.consequence,
        hint: opt.hint,
      };
      this.onStateChange('success', this.feedback, step);
    } else {
      const rightOpt = step.options.find((o) => o.correct);
      this.feedback = {
        type: 'error',
        message: opt.consequence,
        hint: `Bon Chemin : ${opt.hint}`,
        suggestedLabel: rightOpt?.label || '',
      };
      this.onStateChange('error', this.feedback, step);
    }
  }

  next() {
    this.currentIndex = Math.min(this.workshops.length - 1, this.currentIndex + 1);
    this.feedback = null;
    this.onStateChange('step', null, this.getCurrent());
  }

  prev() {
    this.currentIndex = Math.max(0, this.currentIndex - 1);
    this.feedback = null;
    this.onStateChange('step', null, this.getCurrent());
  }
}
