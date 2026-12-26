const { app } = require('@azure/functions');
const { EmailClient } = require('@azure/communication-email');
const { handleContact } = require('../contact');

app.http('contact', {
  methods: ['POST'],
  authLevel: 'anonymous',
  route: 'contact',
  handler: async (request) => {
    const connection = process.env.AZURE_COMMUNICATION_CONNECTION_STRING;
    const sender = process.env.CONTACT_SENDER_ADDRESS;
    const send = connection ? async (message) => {
      const client = new EmailClient(connection);
      const poller = await client.beginSend(message);
      const result = await poller.pollUntilDone();
      if (result.status !== 'Succeeded') throw new Error('Email was not sent.');
    } : null;
    return handleContact(request, send, sender);
  },
});
