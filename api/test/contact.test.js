const { test } = require('node:test');
const assert = require('node:assert/strict');
const { validate, buildEmail, handleContact } = require('../src/contact');
const base = { type: 'performance', name: 'Visitor', email: 'visitor@example.com', message: 'An event enquiry' };
const request = data => new Request('https://aninditamusic.com/api/contact', {
  method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data),
});

test('all enquiry types route to their alias, include relevant details only, and use visitor Reply-To', async () => {
  for (const [type, extras, expected, recipient] of [
    ['performance', { venue: 'Seattle', course: 'bengali' }, 'City / venue: Seattle', 'performance@aninditamusic.com'],
    ['lesson', { course: 'bengali', ageGroup: '6-12', availability: 'Weekends', venue: 'Ignored' }, 'Course interest: Bengali light music vocal', 'lesson@aninditamusic.com'],
    ['other', { subject: 'Collaboration', course: 'classical' }, 'Subject: Collaboration', 'info@aninditamusic.com'],
  ]) {
    let sent;
    const result = await handleContact(request({ ...base, type, ...extras, recipient: 'untrusted@example.com' }), async email => { sent = email; }, 'verified@example.com');
    assert.equal(result.status, 200);
    assert.deepEqual(sent.recipients.to, [{ address: recipient }]);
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
  for (const [type, recipient] of [
    ['performance', 'performance@aninditamusic.com'],
    ['lesson', 'lesson@aninditamusic.com'],
    ['other', 'info@aninditamusic.com'],
  ]) {
    const req = new Request('https://aninditamusic.com/api/contact', { method: 'POST', body: new URLSearchParams({ ...base, type, course: 'classical', ageGroup: '18+' }) });
    let sent;
    const result = await handleContact(req, async email => { sent = email; }, 'sender@example.com');
    assert.equal(result.status, 200);
    assert.ok(result.body.includes('Enquiry sent'));
    assert.ok(result.body.includes(`mailto:${recipient}`));
    assert.equal(sent.recipients.to[0].address, recipient);
  }
});

test('lesson optional fields are accepted and HTML is sent as plain text', () => {
  const data = validate({ ...base, type: 'lesson', course: 'classical', ageGroup: '18+', message: '<script>not markup</script>' });
  assert.equal(buildEmail(data, 'sender@example.com').content.plainText.includes(data.message), true);
});

test('lesson enquiries require an allowed age group and exclude Bollywood', async () => {
  for (const ageGroup of ['6-12', '12-18', '18+']) {
    const data = validate({ ...base, type: 'lesson', course: 'classical', ageGroup });
    assert.ok(buildEmail(data, 'sender@example.com').content.plainText.includes(`Student age group: ${ageGroup}`));
  }
  for (const extras of [{ course: 'classical' }, { course: 'classical', ageGroup: '' }, { course: 'classical', ageGroup: 'under-6' }, { ageGroup: '18+', course: 'bollywood' }, { ageGroup: '18+', course: 'guidance' }, { ageGroup: '18+', course: '' }]) {
    let sent = false;
    const result = await handleContact(request({ ...base, type: 'lesson', ...extras }), async () => { sent = true; }, 'sender@example.com');
    assert.equal(result.status, 400);
    assert.equal(sent, false);
  }
});

test('lesson class formats are validated and included in the email', () => {
  const otherLesson = validate({ ...base, type: 'lesson', ageGroup: '18+', course: 'other' });
  assert.ok(buildEmail(otherLesson, 'sender@example.com').content.plainText.includes('Course interest: Other'));
  for (const [lessonMode, label] of [['in-person', 'In-person (Redmond, WA)'], ['online', 'Online']]) {
    const data = validate({ ...base, type: 'lesson', course: 'classical', ageGroup: '18+', lessonMode });
    assert.ok(buildEmail(data, 'sender@example.com').content.plainText.includes(`Class format: ${label}`));
  }
  assert.throws(() => validate({ ...base, type: 'lesson', course: 'classical', ageGroup: '18+', lessonMode: 'invalid' }));
  assert.equal(validate({ ...base, lessonMode: 'online' }).lessonMode, undefined);
});
