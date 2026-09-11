const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const template = fs.readFileSync(require('node:path').join(__dirname, '../skills/makerworld-listing/assets/review.html'), 'utf8');

for (const mode of ['clipboard', 'fallback', 'failure']) {
  test(`copy title, description and tags: ${mode}`, async () => {
    const script = template.match(/<script>([\s\S]*?)<\/script>/);
    assert.ok(script, 'Copy interaction script exists');
    const copied = [];
    let temporary;
    const buttons = ['title-copy', 'listing-copy', 'tags-copy'].map(id => ({
      dataset: {copySource: id}, addEventListener(type, handler) { this.click = handler; }
    }));
    const elements = {
      'title-copy': {value: 'Compact tray'},
      'listing-copy': {value: '# Tray\n\nDescription'},
      'tags-copy': {value: 'storage, kitchen & home'},
      'copy-status': {textContent: ''}
    };
    const document = {
      querySelectorAll: () => buttons, getElementById: id => elements[id],
      activeElement: {focus() {}}, body: {appendChild() {}},
      createElement: () => (temporary = {style: {}, select() {}, remove() {}}),
      execCommand: () => { if (mode === 'failure') return false; copied.push(temporary.value); return true; }
    };
    const navigator = {clipboard: {writeText: async text => {
      if (mode !== 'clipboard') throw new Error('Clipboard denied');
      copied.push(text);
    }}};
    vm.runInNewContext(script[1], {document, navigator});
    for (const button of buttons) await button.click();
    if (mode === 'failure') {
      assert.match(elements['copy-status'].textContent, /could not copy/i);
    } else {
      assert.deepEqual(copied, ['Compact tray', '# Tray\n\nDescription', 'storage, kitchen & home']);
      assert.match(elements['copy-status'].textContent, /copied/i);
    }
  });
}
