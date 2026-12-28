const recipients = {
  performance: 'performance@aninditamusic.com',
  lesson: 'lesson@aninditamusic.com',
  other: 'info@aninditamusic.com',
};
const common = { name: 100, email: 200, phone: 40, message: 3000 };
const fields = {
  performance: { eventType: 150, organisation: 150, date: 10, venue: 200, performanceFormat: 100, repertoire: 100, duration: 100, budget: 100 },
  lesson: { course: 100, experience: 100, ageGroup: 100, guardian: 100, lessonMode: 100, lessonFormat: 100, location: 150, availability: 300 },
  other: { subject: 150 },
};
const labels = {
  name: 'Name', email: 'Email', phone: 'Phone', message: 'Message',
  eventType: 'Event type', organisation: 'Organisation', date: 'Event date',
  venue: 'City / venue', performanceFormat: 'Performance format', repertoire: 'Repertoire',
  duration: 'Duration', budget: 'Budget', course: 'Course interest', experience: 'Experience',
  ageGroup: 'Student age group', guardian: 'Parent / guardian', lessonMode: 'Class format',
  lessonFormat: 'Lesson format', location: 'Location / time zone', availability: 'Availability',
  subject: 'Subject',
};
const courses = { classical: 'Hindustani classical vocal', bengali: 'Bengali light music vocal', other: 'Other' };
const lessonModes = { 'in-person': 'In-person (Redmond, WA)', online: 'Online' };

function validate(data) {
  if (!data || typeof data !== 'object' || typeof data.type !== 'string' || !Object.hasOwn(fields, data.type)) throw new Error('Choose an enquiry type.');
  const clean = { type: data.type };
  for (const [key, limit] of Object.entries({ ...common, ...fields[data.type] })) {
    if (data[key] !== undefined && typeof data[key] !== 'string') throw new Error('Invalid form field.');
    clean[key] = (data[key] || '').trim();
    if (clean[key].length > limit || /[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/.test(clean[key])) throw new Error('Invalid form field.');
  }
  if (!clean.name || !clean.message || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(clean.email)) throw new Error('Enter your name, a valid email, and a message.');
  if (/[\r\n]/.test(clean.name)) throw new Error('Invalid name.');
  if (clean.type === 'lesson' && !Object.hasOwn(courses, clean.course)) throw new Error('Choose a lesson option.');
  if (clean.type === 'lesson' && !['6-12', '12-18', '18+'].includes(clean.ageGroup)) throw new Error('Choose a student age group.');
  if (clean.type === 'lesson' && clean.lessonMode && !Object.hasOwn(lessonModes, clean.lessonMode)) throw new Error('Choose a class format.');
  if (clean.date) {
    const date = new Date(clean.date);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(clean.date) || !Number.isFinite(date.getTime()) || date.toISOString().slice(0, 10) !== clean.date) throw new Error('Enter a valid event date.');
  }
  return clean;
}

function buildEmail(data, senderAddress) {
  const typeLabel = { performance: 'Performance', lesson: 'Lessons', other: 'Other' }[data.type];
  const lines = [`Website enquiry: ${typeLabel}`, ''];
  for (const [key, value] of Object.entries(data)) {
    if (key !== 'type' && value) lines.push(`${labels[key]}: ${key === 'course' ? courses[value] : key === 'lessonMode' ? lessonModes[value] : value}`);
  }
  return {
    senderAddress,
    recipients: { to: [{ address: recipients[data.type] }] },
    replyTo: [{ address: data.email, displayName: data.name }],
    content: { subject: `Website enquiry - ${typeLabel} - ${data.name}`, plainText: lines.join('\n\n') },
  };
}

async function handleContact(request, send, senderAddress) {
  let recipient = recipients.other;
  const json = (request.headers.get('content-type') || '').includes('application/json');
  const respond = (status, body) => json
    ? { status, jsonBody: body, headers: { 'Cache-Control': 'no-store' } }
    : { status, headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' }, body: `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Contact Anindita</title><body><h1>${body.ok ? 'Enquiry sent' : 'Enquiry not sent'}</h1><p>${body.ok ? 'Thank you. Your enquiry has been emailed to Anindita.' : body.error}</p><p><a href="/contact.html">Return to Contact</a> or email <a href="mailto:${recipient}">${recipient}</a>.</p></body></html>` };
  let data;
  try {
    data = json ? await request.json() : Object.fromEntries(await request.formData());
    if (typeof data.website === 'string' && data.website.trim()) return respond(400, { error: 'Unable to send this enquiry.' });
    data = validate(data);
    recipient = recipients[data.type];
  } catch {
    return respond(400, { error: 'Please check your enquiry type, name, email, message, and lesson details (including student age group).' });
  }
  if (!senderAddress || !send) return respond(503, { error: 'Email delivery is not configured yet. Please email Anindita directly.' });
  try {
    await send(buildEmail(data, senderAddress));
    return respond(200, { ok: true });
  } catch {
    return respond(502, { error: 'Email delivery could not be confirmed. Please email Anindita directly.' });
  }
}

module.exports = { validate, buildEmail, handleContact };
