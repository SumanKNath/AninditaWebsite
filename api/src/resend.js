function createResendSender(apiKey, fetchEmail = fetch) {
  if (!apiKey) return null;
  return async message => {
    const response = await fetchEmail('https://api.resend.com/emails', {
      method: 'POST',
      headers: { Authorization: `Bearer ${apiKey}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        from: message.senderAddress,
        to: message.recipients.to.map(recipient => recipient.address),
        reply_to: message.replyTo.map(recipient => recipient.address),
        subject: message.content.subject,
        text: message.content.plainText,
      }),
      signal: AbortSignal.timeout(20000),
    });
    if (!response.ok) throw new Error('Email provider rejected the request.');
    const result = await response.json();
    if (typeof result.id !== 'string' || !result.id) throw new Error('Email provider did not confirm acceptance.');
  };
}

module.exports = { createResendSender };
