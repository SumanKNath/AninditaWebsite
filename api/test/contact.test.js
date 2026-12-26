const { test } = require('node:test');
const assert = require('node:assert/strict');
const { validate, buildEmail, handleContact } = require('../src/contact');
const base = { type: 'performance', name: 'Visitor', email: 'visitor@example.com', message: 'An event enquiry' };
const request = data => new Request('https://aninditamusic.com/api/contact', {
  method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data),
});

test('all enquiry types include relevant details only and use visitor Reply-To', async () => {
  for (const [type, extras, expected] of [
    ['performance', { venue: 'Seattle', course: 'bengali' }, 'City / venue: Seattle'],
    ['lesson', { course: 'bengali', availability: 'Weekends', venue: 'Ignored' }, 'Course interest: Bengali light music vocal'],
    ['other', { subject: 'Collaboration', course: 'classical' }, 'Subject: Collaboration'],
  ]) {
    let sent;
    const result = await handleContact(request({ ...base, type, ...extras }), async email => { sent = email; }, 'verified@example.com');
    assert.equal(result.status, 200);
    assert.equal(sent.recipients.to[0].address, 'anindita.das@gmail.com');
    assert.equal(sent.replyTo[0].address, base.email);
    assert.ok(sent.content.plainText.includes(expected));
    assert.ok(!sent.content.plainText.includes('Ignored'));
    if (type !== 'lesson') assert.ok(!sent.content.plainText.includes('Course interest:'));
  }
});

test('invalid input and honeypot never send email', async () => {
  for (const changes of [
    { type: 'invalid' }, { type: '__proto__' }, { type: ['lesson'] }, { email: 'invalid' }, { name: '' },
    { message: 'x'.repeat(3001) }, { name: 'Header\r\nInjection' },
    { date: '2026-02-30' }, { website: 'spam' }, { type: 'lesson', course: 'invalid' },
  ]) {
    const result = await handleContact(request({ ...base, ...changes }), () => { throw new Error('Must not send'); }, 'sender@example.com');
    assert.equal(result.status, 400);
  }
});

test('missing configuration and provider failure do not claim success', async () => {
  assert.equal((await handleContact(request(base), null, '')).status, 503);
  const result = await handleContact(request(base), async () => { throw new Error('private provider error'); }, 'sender@example.com');
  assert.equal(result.status, 502);
  assert.ok(!JSON.stringify(result).includes('private provider error'));
});

test('no-JavaScript form submissions are supported', async () => {
  const req = new Request('https://aninditamusic.com/api/contact', { method: 'POST', body: new URLSearchParams(base) });
  const result = await handleContact(req, async () => {}, 'sender@example.com');
  assert.equal(result.status, 200);
  assert.ok(result.body.includes('Enquiry sent'));
});

test('lesson optional fields are accepted and HTML is sent as plain text', () => {
  const data = validate({ ...base, type: 'lesson', message: '<script>not markup</script>' });
  assert.equal(buildEmail(data, 'sender@example.com').content.plainText.includes(data.message), true);
});
