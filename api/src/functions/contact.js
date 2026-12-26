const { app } = require('@azure/functions');
const { handleContact } = require('../contact');
const { createResendSender } = require('../resend');

app.http('contact', {
  methods: ['POST'],
  authLevel: 'anonymous',
  route: 'contact',
  handler: async (request) => {
    const sender = process.env.CONTACT_SENDER_ADDRESS;
    const send = createResendSender(process.env.RESEND_API_KEY);
    return handleContact(request, send, sender);
  },
});
