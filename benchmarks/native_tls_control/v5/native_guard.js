(() => {
  const counts = {submitCalls: 0, requestSubmitCalls: 0, submitEvents: 0};
  let revision = 0;
  new MutationObserver(() => { revision++; }).observe(document, {subtree:true, childList:true, attributes:true, characterData:true});
  Object.defineProperty(window, '__unseen97DOMRevision', {
    value: () => revision, configurable: false, writable: false
  });
  Object.defineProperty(window, '__unseen97GuardSnapshot', {
    value: () => ({...counts}), configurable: false, writable: false
  });
  if (typeof HTMLFormElement === 'function') {
    for (const [method, counter] of [['submit', 'submitCalls'], ['requestSubmit', 'requestSubmitCalls']]) {
      Object.defineProperty(HTMLFormElement.prototype, method, {
        value: function () { counts[counter]++; }, configurable: false, writable: false
      });
    }
  }
  addEventListener('submit', event => {
    counts.submitEvents++;
    event.preventDefault();
    event.stopImmediatePropagation();
  }, true);
})();
