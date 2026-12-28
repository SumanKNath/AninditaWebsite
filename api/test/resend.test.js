const { test } = require('node:test');
const assert = require('node:assert/strict');
const { createResendSender } = require('../src/resend');
const { validate, buildEmail, handleContact } = require('../src/contact');

test('Resend receives verified sender, routed aliases, visitor Reply-To, and plain text', async () => {
  for (const [type, recipient] of [
    ['performance', 'performance@aninditamusic.com'],
    ['lesson', 'lesson@aninditamusic.com'],
    ['other', 'info@aninditamusic.com'],
  ]) {
    const send = createResendSender('test-key-not-a-credential', async (url, options) => {
      assert.equal(url, 'https://api.resend.com/emails');
      assert.equal(options.method, 'POST');
      assert.equal(options.headers.Authorization, 'Bearer test-key-not-a-credential');
      const body = JSON.parse(options.body);
      assert.equal(body.from, 'website@mail.aninditamusic.com');
      assert.deepEqual(body.to, [recipient]);
      assert.deepEqual(body.reply_to, ['visitor@example.com']);
      assert.ok(body.subject.includes('Website enquiry'));
      assert.ok(body.text.includes('Test enquiry'));
      assert.equal(options.signal.aborted, false);
      return new Response(JSON.stringify({ id: 'test-email-id' }), { status: 200 });
    });
    const req = new Request('https://aninditamusic.com/api/contact', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ type, name: 'Visitor', email: 'visitor@example.com', message: 'Test enquiry', course: 'classical', ageGroup: '18+' }),
    });
    assert.equal((await handleContact(req, send, 'website@mail.aninditamusic.com')).status, 200);
  }
});

test('missing key is unconfigured; rejection, malformed response, and network failures never succeed', async () => {
  assert.equal(createResendSender(''), null);
  const message = buildEmail(validate({ type: 'other', name: 'Visitor', email: 'visitor@example.com', message: 'Test enquiry' }), 'website@mail.aninditamusic.com');
  for (const provider of [
    async () => new Response(JSON.stringify({ message: 'Unverified domain' }), { status: 403 }),
    async () => new Response('{}', { status: 200 }),
    async () => new Response('Not JSON', { status: 200 }),
    async () => { throw new Error('Network failure'); },
  ]) {
    await assert.rejects(createResendSender('test-key-not-a-credential', provider)(message));
  }
});
