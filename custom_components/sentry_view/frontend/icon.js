// Home Assistant colours sidebar SVGs according to the active theme.
(() => {
  const icons = window.customIcons ??= {};
  icons["sentry-view"] = {
    async getIcon() {
      return {
        viewBox: "0 0 24 24",
        path: "M0 12Q12 -2 24 12Q12 26 0 12Z M2.6 12Q12 22.5 21.4 12Q12 1.5 2.6 12Z M17.1 12a5.1 5.1 0 1 1-10.2 0a5.1 5.1 0 1 1 10.2 0 M15.5 12a3.5 3.5 0 1 0-7 0a3.5 3.5 0 1 0 7 0 M13.5 12a1.5 1.5 0 1 1-3 0a1.5 1.5 0 1 1 3 0"
      };
    }
  };
})();
